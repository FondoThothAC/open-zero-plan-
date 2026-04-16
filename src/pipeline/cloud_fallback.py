# src/pipeline/cloud_fallback.py
import asyncio
import time
import logging
from typing import Callable, Any, Dict

logger = logging.getLogger(__name__)

class CloudFallbackManager:
    def __init__(self, local_client: Any, cloud_config: Dict):
        self.local = local_client
        self.cloud_url = cloud_config.get("endpoint", "https://ollama.cloud.proxy/v1")
        self.cloud_model = cloud_config.get("fallback_model", "qwen2.5:7b")
        self.threshold_seconds = cloud_config.get("timeout", 45.0)

    async def execute_with_fallback(self, task_name: str, local_call_fn: Callable, *args, **kwargs) -> Any:
        start = time.time()
        try:
            # Intento local con timeout
            return await asyncio.wait_for(local_call_fn(*args, **kwargs), timeout=self.threshold_seconds)
        except asyncio.TimeoutError:
            elapsed = time.time() - start
            logger.warning(f"⏱️ Timeout local en '{task_name}' ({elapsed:.1f}s). Activando fallback cloud...")
            return await self._route_to_cloud(task_name, local_call_fn, *args, **kwargs)

    async def _route_to_cloud(self, task_name: str, fn, *args, **kwargs):
        """Adapta la misma llamada a un endpoint Ollama remoto compatible"""
        logger.info(f"☁️ Ejecutando '{task_name}' en cloud: {self.cloud_model}")
        try:
            # Reutiliza la estructura de kwargs pero cambia la URL y modelo
            cloud_kwargs = kwargs.copy()
            cloud_kwargs["model"] = self.cloud_model
            # En cloud sí mantenemos caliente para performance
            if "options" in cloud_kwargs:
                cloud_kwargs["options"]["keep_alive"] = "1m" 
            return await self._http_post_json(f"{self.cloud_url}/api/chat", cloud_kwargs)
        except Exception as e:
            logger.error(f"❌ Fallback cloud falló: {e}")
            raise RuntimeError(f"Fallo local y cloud para {task_name}")

    async def _http_post_json(self, url: str, payload: Dict) -> Dict:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as resp:
                return await resp.json()
