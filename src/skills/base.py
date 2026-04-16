from abc import ABC,abstractmethod;from typing import Dict,Any,Optional;import logging
logger=logging.getLogger(__name__)
class ZeroClawSkill(ABC):
    @property@abstractmethod
    def metadata(self)->dict:pass
    @abstractmethod
    async def execute(self,session_id:str,params:Dict[str,Any],context:Dict[str,Any])->Dict[str,Any]:pass
    def validate_locks(self,generated:Dict[str,Any],locked:Dict[str,Any])->Dict[str,Any]:
        if not locked:return generated
        final=generated.copy()if isinstance(generated,dict)else{}
        for k,v in locked.items():
            if k in final:logger.info(f"🔒 Lock Apply: {k} (Override IA with User Value)");final[k]=v
        return final
    def build_prompt(self,base:str,locked:Dict,context:str="")->str:
        locks="\n".join([f"- {k}: {v}"for k,v in locked.items()])
        full_context = f"\n\nCONTEXTO:\n{context}" if context else ""
        locks_section = f"\n\n🔒 LEYES INMUTABLES (DEBES RESPETAR ESTOS DATOS):\n{locks}" if locks else ""
        return f"{base}{locks_section}{full_context}"
