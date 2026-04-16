import time
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

class SessionManager:
    def __init__(self):
        # En producción esto debería estar en Redis/Base de Datos
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, user_id: str, project_config: Dict[str, Any]) -> str:
        import uuid
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "user_id": user_id,
            "project_config": project_config,
            "status": "started",
            "progress": {},
            "locked_fields": {},
            "outputs": {},
            "errors": [],
            "created_at": time.time()
        }
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self.sessions.get(session_id)

    def lock_field(self, session_id: str, field_path: str, user_value: Any) -> bool:
        session = self.get_session(session_id)
        if not session:
            return False
        
        session["locked_fields"][field_path] = user_value
        return True

    def update_progress(self, session_id: str, task: str, progress: float, output: Any = None):
        session = self.get_session(session_id)
        if session:
            session["progress"][task] = progress
            if output:
                session["outputs"][task] = output
            if progress == 100:
                session["status"] = "processing"
            elif progress == -1:
                session["status"] = "error"
