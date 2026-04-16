import redis.asyncio as redis,json,asyncio,time,logging;from enum import IntEnum;from typing import Callable,Optional,Dict,Any
logger=logging.getLogger(__name__)
class Priority(IntEnum):CRITICAL=1;HIGH=2;MEDIUM=3;LOW=4
class QueueManager:
    def __init__(self,redis_url:str="redis://localhost:6379/0"):
        self.redis=redis.from_url(redis_url,decode_responses=True);self.queues={p:f"zc:q:{p.name}"for p in Priority};self._running=False
    async def enqueue(self,task_name:str,payload:Dict[str,Any],priority:Priority):
        task={"task_name":task_name,"payload":payload,"ts":time.time(),"status":"pending","attempts":0}
        await self.redis.lpush(self.queues[priority],json.dumps(task,default=str))
    async def get_next(self)->tuple[Optional[Priority],Optional[Dict]]:
        for p in Priority:
            raw=await self.redis.rpop(self.queues[p])
            if raw:return p,json.loads(raw)
        return None,None
    async def worker_loop(self,execute:Callable,max_concurrent:int=2):
        self._running=True;sem=asyncio.Semaphore(max_concurrent)
        async def run(t):
            async with sem:
                try:await execute(t["task_name"],t["payload"])
                except Exception as e:
                    logger.error(f"❌ Task {t['task_name']} failed: {e}")
                    if t.get("attempts",0)<3:t["attempts"]+=1;await self.redis.lpush(self.queues[Priority.MEDIUM],json.dumps(t,default=str))
        while self._running:
            p,task=await self.get_next()
            if task: asyncio.create_task(run(task))
            else: await asyncio.sleep(0.5)
    async def close(self):self._running=False;await self.redis.close()
