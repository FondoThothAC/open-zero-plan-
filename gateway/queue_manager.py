import asyncio
import json
import logging
from enum import IntEnum
from typing import Dict, Any, Callable, Optional

logger = logging.getLogger(__name__)

class Priority(IntEnum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class QueueManager:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis = None
        self.is_running = False
        self._queues = {p: f"plania:queue:{p.name}" for p in Priority}

    async def connect(self):
        try:
            import redis.asyncio as redis
            self.redis = redis.from_url(self.redis_url, decode_responses=True)
            logger.info(f"🔗 Conectado a Redis en {self.redis_url}")
        except ImportError:
            logger.warning("⚠️ redis-py no instalado. Usando cola en memoria (solo para pruebas).")
            self.redis = None

    async def enqueue(self, task_name: str, payload: Dict[str, Any], priority: Priority = Priority.MEDIUM):
        task = {
            "task_name": task_name,
            "payload": payload,
            "priority": int(priority)
        }
        if self.redis:
            await self.redis.lpush(self._queues[priority], json.dumps(task))
        else:
            # Fallback simple en memoria si no hay Redis (no recomendado para prod)
            logger.info(f"📥 [MEM-QUEUE] Encolando {task_name}")
            # Aquí se podría implementar una lista simple si se desea

    async def worker_loop(self, execute_callback: Callable, max_concurrent: int = 1):
        if not self.redis:
            await self.connect()
        
        self.is_running = True
        logger.info(f"⚙️ Worker loop iniciado (max_concurrent={max_concurrent})")
        
        semaphore = asyncio.Semaphore(max_concurrent)

        while self.is_running:
            # Revisar colas por prioridad
            task_found = False
            if self.redis:
                for priority in Priority:
                    # BRPOP bloquea pero aquí usamos RPOP para no bloquear todo el loop si hay múltiples colas
                    task_json = await self.redis.rpop(self._queues[priority])
                    if task_json:
                        task = json.loads(task_json)
                        asyncio.create_task(self._wrapped_execute(execute_callback, task, semaphore))
                        task_found = True
                        break
            
            if not task_found:
                await asyncio.sleep(1)

    async def _wrapped_execute(self, callback: Callable, task: Dict, semaphore: asyncio.Semaphore):
        async with semaphore:
            await callback(task["task_name"], task["payload"])

    async def close(self):
        self.is_running = False
        if self.redis:
            await self.redis.close()
