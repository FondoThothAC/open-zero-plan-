from src.skills.base import ZeroClawSkill;import json,re,logging;from typing import Dict,Any
logger=logging.getLogger(__name__)
class MarketResearch(ZeroClawSkill):
    @property
    def metadata(self):return{"name":"MarketResearch","version":"2.1","desc":"Investigación industrial CBIT-01 con candados"}
    async def execute(self,session_id:str,params:Dict[str,Any],context:Dict[str,Any])->Dict[str,Any]:
        llm,rag,locked=context.get("llm_client"),context.get("rag_engine"),context.get("locked_fields",{})
        industry,region=params.get("industry","general"),params.get("region","MX")
        
        # Consultar RAG si existe, sino simular
        ctx = ""
        if rag: 
            search_results = await rag.query(f"mercado {industry} {region} tendencias",top_k=3)
            ctx = str(search_results)
            
        prompt=self.build_prompt(
            f"Eres un analista experto. Genera un JSON para el análisis de mercado de {industry} en {region}. Estructura oficial CBIT-01: {{\"target\":\"...\",\"size\":\"...\",\"competitors\":[],\"swot\":{{\"S\":[],\"W\":[],\"O\":[],\"T\":[]}}}}",
            locked,
            ctx
        )
        try:
            # Seleccionamos modelo estructurado (Qwen)
            model = context["profile"]["models"]["structured"]
            res=await llm.generate_chat(model=model, messages=[{"role":"user","content":prompt}], temperature=0.3)
            
            # Extraer JSON de la respuesta
            json_match = re.search(r'\{.*\}', res, re.DOTALL)
            data = json.loads(json_match.group()) if json_match else {}
            
            return {"success":True,"section":"market","data":self.validate_locks(data,locked)}
        except Exception as e:
            logger.error(f"❌ MarketResearch v2.1 failed: {e}")
            return {"success":False,"error":str(e),"data":locked}
