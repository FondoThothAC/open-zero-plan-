from src.skills.base import ZeroClawSkill;import json,re,logging;from typing import Dict,Any
logger=logging.getLogger(__name__)
class MarketResearch(ZeroClawSkill):
    @property
    def metadata(self):return{"name":"MarketResearch","version":"2.2","desc":"Investigación UNISON 2026 con Embalaje y Etiquetado"}
    async def execute(self,session_id:str,params:Dict[str,Any],context:Dict[str,Any])->Dict[str,Any]:
        llm,rag,locked=context.get("llm_client"),context.get("rag_engine"),context.get("locked_fields",{})
        industry,region=params.get("industry","general"),params.get("region","MX")
        
        prompt=self.build_prompt(
            f"Eres un analista experto de la UNISON. Genera un JSON para el análisis de mercado de {industry} en {region}. "
            f"DEBES incluir una sección 'packaging' con: 'type' (primario/secundario), 'functions' (protección, simplificación, estímulo) "
            f"y 'labeling' (requisitos legales, marca, componentes). "
            f"Estructura: {{\"target\":\"...\",\"packaging\":{{\"strategy\":\"...\",\"labeling_reqs\":[]}},\"swot\":{{\"F\":[],\"O\":[],\"D\":[],\"A\":[]}}}}",
            locked
        )
        try:
            model = context["profile"]["models"]["structured"]
            res=await llm.generate_chat(model=model, messages=[{"role":"user","content":prompt}], temperature=0.3)
            json_match = re.search(r'\{.*\}', res, re.DOTALL)
            data = json.loads(json_match.group()) if json_match else {}
            return {"success":True,"section":"market","data":self.validate_locks(data,locked)}
        except Exception as e:
            logger.error(f"❌ MarketResearch v2.2 failed: {e}")
            return {"success":False,"error":str(e),"data":locked}
