import asyncio
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class SSEHandler:
    def __init__(self):
        # Mapeo de session_id -> lista de colas de eventos
        self.listeners: Dict[str, List[asyncio.Queue]] = {}

    async def connect(self, session_id: str):
        """Generador para el endpoint SSE"""
        queue = asyncio.Queue()
        if session_id not in self.listeners:
            self.listeners[session_id] = []
        self.listeners[session_id].append(queue)
        
        logger.info(f"📡 Nuevo cliente SSE conectado a sesión {session_id}")
        
        try:
            while True:
                # Esperar eventos para esta sesión
                data = await queue.get()
                yield f"data: {json.dumps(data)}\n\n"
        except asyncio.CancelledError:
            logger.info(f"📡 Cliente SSE desconectado de sesión {session_id}")
        finally:
            if session_id in self.listeners:
                self.listeners[session_id].remove(queue)
                if not self.listeners[session_id]:
                    del self.listeners[session_id]

    async def emit(self, session_id: str, event_type: str, data: Any):
        """Emite un evento a todos los clientes de una sesión"""
        if session_id in self.listeners:
            payload = {
                "event": event_type,
                "data": data
            }
            logger.debug(f"📤 Emitiendo SSE {event_type} a {session_id}")
            for queue in self.listeners[session_id]:
                await queue.put(payload)
