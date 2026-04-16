import aiohttp
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", keep_alive: str = "0s"):
        self.base_url = base_url
        self.keep_alive = keep_alive
        self.session = None

    async def _get_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session

    async def chat(self, model: str, messages: List[Dict[str, str]], options: Optional[Dict[str, Any]] = None) -> str:
        session = await self._get_session()
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "keep_alive": self.keep_alive,
            "options": options or {}
        }
        
        async with session.post(f"{self.base_url}/api/chat", json=payload) as resp:
            if resp.status != 200:
                error_body = await resp.text()
                raise RuntimeError(f"Ollama API Error ({resp.status}): {error_body}")
            
            data = await resp.json()
            return data["message"]["content"]

    async def generate_json(self, prompt: str, model: str = "qwen2.5:1.5b", options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Fuerza la salida a formato JSON si el modelo lo permite"""
        session = await self._get_session()
        payload = {
            "model": model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "keep_alive": self.keep_alive,
            "options": options or {}
        }
        
        async with session.post(f"{self.base_url}/api/generate", json=payload) as resp:
            data = await resp.json()
            try:
                return json.loads(data["response"])
            except:
                logger.error(f"Fallo al parsear JSON de Ollama: {data['response']}")
                return {"raw_response": data["response"]}

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()
