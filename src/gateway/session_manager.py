import uuid,time,asyncio,logging;from typing import Dict,Any,Optional
logger=logging.getLogger(__name__)
class SessionManager:
    def __init__(self):self._sessions:Dict[str,Dict]={};self._lock=asyncio.Lock()
    async def create(self,user_id:str,config:Dict)->str:
        sid=uuid.uuid4().hex
        async with self._lock:self._sessions[sid]={"user_id":user_id,"config":config,"locked_fields":{},"progress":{},"outputs":{},"errors":[],"status":"init","created_at":time.time()}
        return sid
    async def lock_field(self,sid:str,path:str,value:Any)->bool:
        async with self._lock:
            if sid not in self._sessions:return False
            self._sessions[sid]["locked_fields"][path]=value;return True
    async def update_progress(self,sid:str,phase:str,pct:int,out:Optional[Dict]=None)->bool:
        async with self._lock:
            s=self._sessions.get(sid)
            if not s:return False
            s["progress"][phase]=max(0,min(100,pct))
            if pct==100 and out:s["outputs"][phase]=out
            s["status"]="completed"if all(v==100 for v in s["progress"].values())else("error"if any(v==-1 for v in s["progress"].values())else"running");return True
    async def get(self,sid:str)->Optional[Dict]:return self._sessions.get(sid)
