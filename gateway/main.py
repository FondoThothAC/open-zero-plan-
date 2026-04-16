# gateway/main.py
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import uuid
import time
import os
import sys

# Ajuste de path para permitir importaciones locales si se corre como script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importamos nuestros componentes ZeroClaw
from .hpm import HardwareProfileManager
from .queue_manager import QueueManager, Priority
from .session_manager import SessionManager
from .zcr_registry import ZCRRegistry
from .sse_handler import SSEHandler
from .ollama_client import OllamaClient
from .rag_engine import RAGEngine

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s'
)
logger = logging.getLogger(__name__)

# =============================================================================
# MODELOS DE DATOS (Pydantic)
# =============================================================================

class StartPlanRequest(BaseModel):
    user_id: str
    idea: str = Field(..., min_length=10, description="Idea del negocio")
    industry: str
    region: str
    locked_fields: Optional[Dict[str, Any]] = Field(default_factory=dict)
    enable_osint: bool = False  # Habilitar búsqueda web vía Moltbot

class LockFieldRequest(BaseModel):
    session_id: str
    field_path: str  # Ej: "financials.revenue_year1"
    value: Any
    reason: Optional[str] = None  # Nota opcional del usuario

class GenerateSectionRequest(BaseModel):
    session_id: str
    section_id: str  # "mercado", "finanzas", "operaciones", etc.
    params: Optional[Dict[str, Any]] = Field(default_factory=dict)

class SkillExecutionResponse(BaseModel):
    success: bool
    session_id: str
    section_id: Optional[str] = None
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

# =============================================================================
# LIFESPAN MANAGER (Startup/Shutdown)
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestiona el ciclo de vida de la aplicación"""
    # === STARTUP ===
    logger.info("🚀 Iniciando ZeroClaw Gateway...")
    
    # 1. Detectar hardware y cargar perfil
    global hpm, queue_mgr, session_mgr, zcr, sse, ollama, rag
    hpm = HardwareProfileManager()
    profile = hpm.get_config()
    logger.info(f"📊 Perfil activo: {profile.get('name', 'unknown')} | Modelo: {profile['models']['structured']}")
    
    # 2. Inicializar componentes centrales
    queue_mgr = QueueManager(redis_url=profile.get("redis_url", "redis://localhost:6379"))
    session_mgr = SessionManager()
    sse = SSEHandler()
    
    # 3. Clientes de IA (con keep_alive del perfil)
    ollama = OllamaClient(
        base_url=profile.get("ollama_url", "http://localhost:11434"),
        keep_alive=profile.get("keep_alive", "0s")
    )
    
    # 4. RAG Engine con modo adaptativo
    rag_mode = profile.get("rag_mode", "chroma_light")
    rag = RAGEngine(mode=rag_mode, data_path="data/knowledge_base")
    
    # 5. Registry de Skills con inyección de dependencias
    zcr = ZCRRegistry(
        profile=profile,
        llm_client=ollama,
        rag_engine=rag,
        session_manager=session_mgr
    )
    
    # 6. Iniciar worker de colas en background
    max_workers = profile.get("max_workers", 1)
    asyncio.create_task(
        queue_mgr.worker_loop(
            execute_callback=_execute_task,
            max_concurrent=max_workers
        )
    )
    
    yield
    
    # === SHUTDOWN ===
    logger.info("🛑 Cerrando ZeroClaw Gateway...")
    await ollama.close()
    await rag.close()
    await queue_mgr.close()

# =============================================================================
# INSTANCIAR APP
# =============================================================================

app = FastAPI(
    title="ZeroClaw Gateway",
    description="API unificada para generación de planes de negocio con IA local",
    version="2.0.0",
    lifespan=lifespan
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================================
# ENDPOINTS PÚBLICOS
# =============================================================================

@app.get("/", tags=["Health"])
async def health_check():
    """Endpoint de salud del servicio"""
    profile = hpm.get_config()
    return {
        "status": "healthy",
        "profile": profile["name"],
        "model_structured": profile["models"]["structured"],
        "model_prose": profile["models"]["prose"],
        "max_workers": profile["max_workers"],
        "timestamp": time.time()
    }

@app.post("/api/plans/start", tags=["Plans"], response_model=Dict[str, str])
async def start_plan(req: StartPlanRequest):
    """
    Crea una nueva sesión de plan de negocio y encola el workflow completo.
    """
    session_id = session_mgr.create_session(
        user_id=req.user_id,
        project_config={
            "idea": req.idea,
            "industry": req.industry,
            "region": req.region,
            "enable_osint": req.enable_osint
        }
    )
    
    # Aplicar candados iniciales si existen
    for field_path, value in (req.locked_fields or {}).items():
        session_mgr.lock_field(session_id, field_path, value)
        logger.info(f"🔒 Campo bloqueado: {field_path}")
    
    # Encolar el workflow principal con prioridad HIGH
    await queue_mgr.enqueue(
        task_name="full_business_plan_workflow",
        payload={"session_id": session_id},
        priority=Priority.HIGH
    )
    
    logger.info(f"📋 Plan iniciado: session_id={session_id}")
    
    # Notificar vía SSE (si el cliente ya está conectado)
    await sse.emit(session_id, "plan_started", {
        "idea": req.idea,
        "industry": req.industry
    })
    
    return {"session_id": session_id, "status": "started"}

@app.post("/api/fields/lock", tags=["Fields"], response_model=Dict[str, Any])
async def lock_field(req: LockFieldRequest):
    """
    Aplica o actualiza un candado en tiempo real.
    La IA NO podrá sobrescribir este campo en generaciones futuras.
    """
    session = session_mgr.get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    success = session_mgr.lock_field(
        session_id=req.session_id,
        field_path=req.field_path,
        user_value=req.value
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to lock field")
    
    # Emitir evento SSE para actualizar UI en tiempo real
    await sse.emit(req.session_id, "field_locked", {
        "field": req.field_path,
        "value": req.value,
        "reason": req.reason,
        "timestamp": time.time()
    })
    
    logger.info(f"🔒 Campo bloqueado: {req.field_path} en sesión {req.session_id}")
    
    return {
        "status": "locked",
        "field": req.field_path,
        "locked_fields_count": len(session_mgr.get_session(req.session_id)["locked_fields"])
    }

@app.post("/api/sections/generate", tags=["Sections"], response_model=SkillExecutionResponse)
async def generate_section(req: GenerateSectionRequest):
    """
    Genera una sección específica del plan de negocio.
    Útil para generación incremental o re-generación de secciones.
    """
    session = session_mgr.get_session(req.session_id)
    if not session:
        return SkillExecutionResponse(
            success=False,
            session_id=req.session_id,
            error="Session not found"
        )
    
    # Encolar la generación de sección con prioridad MEDIUM
    await queue_mgr.enqueue(
        task_name="generate_section",
        payload={
            "session_id": req.session_id,
            "section_id": req.section_id,
            "params": req.params or {}
        },
        priority=Priority.MEDIUM
    )
    
    # Respuesta inmediata (el resultado llega vía SSE)
    return SkillExecutionResponse(
        success=True,
        session_id=req.session_id,
        section_id=req.section_id
    )

@app.get("/api/sse/{session_id}", tags=["Realtime"])
async def sse_endpoint(request: Request, session_id: str):
    """
    Endpoint para Server-Sent Events (SSE).
    El frontend Next.js se conecta aquí para recibir actualizaciones en tiempo real.
    """
    session = session_mgr.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return StreamingResponse(
        sse.connect(session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Desactivar buffering en Nginx
        }
    )

@app.get("/api/plans/{session_id}/status", tags=["Plans"])
async def get_plan_status(session_id: str):
    """
    Consulta el estado actual de un plan de negocio.
    Fallback para clientes que no soportan SSE.
    """
    session = session_mgr.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "status": session["status"],
        "progress": session["progress"],
        "locked_fields": session["locked_fields"],
        "outputs": session["outputs"],
        "errors": session.get("errors", []),
        "created_at": session["created_at"]
    }

@app.get("/api/profile", tags=["System"])
async def get_active_profile():
    """Retorna el perfil de hardware activo y configuración actual"""
    profile = hpm.get_config()
    hw = hpm.system_info
    return {
        "hardware": hw,
        "profile": profile,
        "capabilities": {
            "max_context_window": profile["context_window"],
            "concurrent_workers": profile["max_workers"],
            "rag_mode": profile["rag_mode"],
            "cloud_fallback": profile.get("cloud_fallback", False)
        }
    }

# =============================================================================
# CALLBACK: EJECUCIÓN DE TAREAS (Worker Loop)
# =============================================================================

async def _execute_task(task_name: str, payload: Dict[str, Any]):
    """
    Callback que el QueueManager invoca para ejecutar tareas.
    Aquí se despachan las tareas a los skills correspondientes.
    """
    session_id = payload.get("session_id")
    if not session_id:
        logger.error("❌ Tarea sin session_id")
        return
    
    session = session_mgr.get_session(session_id)
    if not session:
        logger.error(f"❌ Session {session_id} no encontrada")
        return
    
    try:
        logger.info(f"⚙️ Ejecutando tarea: {task_name} | Session: {session_id}")
        
        # Despachar según el nombre de la tarea
        if task_name == "full_business_plan_workflow":
            result = await zcr.execute_workflow(
                workflow_name="full_business_plan",
                session_id=session_id,
                session_data=session
            )
            
        elif task_name == "generate_section":
            section_id = payload.get("section_id")
            params = payload.get("params", {})
            result = await zcr.execute_skill(
                skill_name="document_generator",  # O el skill específico de la sección
                session_id=session_id,
                params={"section_id": section_id, **params},
                context={"locked_fields": session["locked_fields"]}
            )
            
        elif task_name == "market_research":
            result = await zcr.execute_skill(
                skill_name="market_research",
                session_id=session_id,
                params=payload,
                context={"locked_fields": session["locked_fields"]}
            )
            
        else:
            raise ValueError(f"Task name desconocido: {task_name}")
        
        # Actualizar progreso y emitir evento de éxito
        session_mgr.update_progress(session_id, task_name, 100, output=result)
        await sse.emit(session_id, "task_complete", {
                "task": task_name,
                "result_summary": f"Completado: {task_name}"
            })
        
        logger.info(f"✅ Tarea completada: {task_name}")
        
    except Exception as e:
        logger.error(f"❌ Error en {task_name}: {str(e)}", exc_info=True)
        
        # Registrar error en sesión y emitir evento de fallo
        session_mgr.update_progress(session_id, task_name, -1)  # -1 = error
        session["errors"].append({
            "task": task_name,
            "error": str(e),
            "timestamp": time.time()
        })
        
        await sse.emit(session_id, "task_error", {
            "task": task_name,
            "error": str(e),
            "recoverable": False
        })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=3002,
        reload=True,
        log_level="info"
    )
