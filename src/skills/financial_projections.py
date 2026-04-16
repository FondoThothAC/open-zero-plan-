from src.skills.base import ZeroClawSkill;import json,re,logging;from typing import Dict,Any
logger=logging.getLogger(__name__)
class FinancialProjections(ZeroClawSkill):
    @property
    def metadata(self):return{"name":"FinancialProjections","version":"2.2","desc":"Proyecciones UNISON 2026: Económica vs Financiera"}
    async def execute(self,session_id:str,params:Dict[str,Any],context:Dict[str,Any])->Dict[str,Any]:
        llm,locked=context.get("llm_client"),context.get("locked_fields",{})
        
        # Lógica de financiamiento como candado
        fin_mode = locked.get("finance.source", "internal_only")
        
        prompt=self.build_prompt(
            f"Eres un experto financiero de la UNISON. Calcula proyecciones para un plan CBIT-01. "
            f"Modo de financiamiento: {fin_mode}. "
            f"Calcula: 1. Capital de Trabajo (Caja, Inventarios, CxC). 2. Evaluación Económica (VAN/TIR con capital propio). "
            f"3. Evaluación Financiera (incluyendo préstamos si aplica). "
            f"Retorna JSON: {{\"working_capital\":{{\"total\":0,\"breakdown\":{{}}}},\"economic_eval\":{{\"tir\":0,\"van\":0}},\"financial_eval\":{{\"tir\":0}}}}",
            locked
        )
        try:
            model = context["profile"]["models"]["structured"]
            res=await llm.generate_chat(model=model, messages=[{"role":"user","content":prompt}], temperature=0.1)
            json_match = re.search(r'\{.*\}', res, re.DOTALL)
            data = json.loads(json_match.group()) if json_match else {}
            return {"success":True,"section":"financials","data":self.validate_locks(data,locked)}
        except Exception as e:
            logger.error(f"❌ FinancialProjections v2.2 failed: {e}")
            return {"success":False,"error":str(e),"data":locked}
