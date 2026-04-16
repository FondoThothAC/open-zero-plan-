import asyncio, logging, time, uuid, json, re
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

from src.hardware.profile_detector import HardwareProfiler
from src.gateway.queue_manager import QueueManager, Priority
from src.gateway.session_manager import SessionManager
from src.chat.orchestrator import ChatOrchestrator, Intent
from src.utils.backup_manager import BackupManager
from src.utils.system_health import SystemHealthChecker

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

# Pydantic Models
class StartPlanReq(BaseModel):
    user_id: str; idea: str = Field(min_length=10); industry: str; region: str
    locked_fields: Optional[Dict[str,Any]] = {}; enable_osint: bool = False

class LockFieldReq(BaseModel):
    session_id: str; field_path: str; value: Any; reason: Optional[str] = None

class ChatMsg(BaseModel):
    session_id: str; message: str

# Globals for logic
hpm: HardwareProfiler = None
qm: QueueManager = None
sm: SessionManager = None
co: ChatOrchestrator = None
bm: BackupManager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global hpm, qm, sm, co, bm
    hpm = HardwareProfiler(); hw = hpm.detect(); profile = hpm.select_profile(hw)
    hpm.generate_env(profile, hw)
    
    qm = QueueManager(); sm = SessionManager(); bm = BackupManager()
    
    # Placeholder para dependencias reales de Chat (LLM/RAG se inyectarán después)
    co = ChatOrchestrator(sm, qm, None, None, None, profile)
    
    asyncio.create_task(qm.worker_loop(_execute_task, max_concurrent=profile.get("max_workers",2)))
    
    logger.info(f"🚀 ZeroClaw Gateway v2.1 iniciado | Perfil: {profile['name']}")
    yield
    await qm.close(); bm.snapshot("shutdown")

app = FastAPI(title="ZeroClaw Gateway", version="2.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Endpoints
@app.get("/")
async def health(): 
    sh = SystemHealthChecker()
    health_status = sh.pre_flight_check()
    p = hpm.select_profile(hpm.detect())
    return {
        "status": "healthy" if health_status["passed"] else "degraded",
        "profile": p["name"],
        "models": p["models"],
        "health": health_status
    }

@app.post("/api/plans/start")
async def start_plan(req: StartPlanReq):
    sid = await sm.create(req.user_id, {"idea":req.idea,"industry":req.industry,"region":req.region})
    for k,v in (req.locked_fields or {}).items(): await sm.lock_field(sid,k,v)
    await qm.enqueue("full_workflow",{"session_id":sid},Priority.HIGH)
    return {"session_id":sid,"status":"started"}

@app.post("/api/fields/lock")
async def lock_field(req: LockFieldReq):
    ok = await sm.lock_field(req.session_id, req.field_path, req.value)
    if not ok: raise HTTPException(404,"Session not found")
    return {"status":"locked","field":req.field_path}

@app.post("/api/chat")
async def chat(req: ChatMsg):
    result = await co.process(req.session_id, req.message)
    return result

@app.websocket("/ws/chat/{session_id}")
async def ws_chat(websocket:WebSocket, session_id:str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            result = await co.process(session_id, data.get("message",""))
            await websocket.send_json(result)
    except WebSocketDisconnect: logger.info(f"🔌 WS disconnected: {session_id}")

@app.get("/api/sse/{session_id}")
async def sse(session_id:str):
    async def event_gen():
        while True:
            s = await sm.get(session_id)
            if s: yield f"data: {json.dumps({'progress':s['progress'],'locked':s['locked_fields'], 'status': s['status']})}\n\n"
            else: break
            await asyncio.sleep(2)
    return StreamingResponse(event_gen(), media_type="text/event-stream")

@app.get("/api/profile")
async def get_profile():
    hw = hpm.detect(); p = hpm.select_profile(hw)
    return {"hardware":hw,"profile":p}

@app.post("/api/backup/create")
async def create_backup(label:str="manual"):
    name = bm.snapshot(label)
    return {"snapshot":name}

async def _execute_task(task_name:str, payload:Dict):
    sid = payload.get("session_id")
    if not sid: return
    logger.info(f"⚙️ Executing {task_name} for {sid}")
    # En versiones futuras aquí se integrarán los skills reales
    await asyncio.sleep(1) 
    await sm.update_progress(sid, task_name, 100)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.gateway.main:app", host="0.0.0.0", port=3002, reload=True)
