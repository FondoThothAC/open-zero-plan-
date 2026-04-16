import logging
import os
import sys
from typing import Dict, Any, Optional

# Ajuste para importar skills
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logger = logging.getLogger(__name__)

class ZCRRegistry:
    def __init__(self, profile: Dict, llm_client: Any, rag_engine: Any, session_manager: Any):
        self.profile = profile
        self.llm = llm_client
        self.rag = rag_engine
        self.session_mgr = session_manager
        self.skills = {}
        self._load_skills()

    def _load_skills(self):
        """Carga dinámica de los skills disponibles en /skills"""
        try:
            from skills.market_research import MarketResearchSkill
            self.skills["market_research"] = MarketResearchSkill()
            logger.info("🛠️ Skill cargado: MarketResearch")
            
            # Aquí se pueden añadir más skills a medida que se implementen
        except ImportError as e:
            logger.error(f"❌ Error al cargar skills: {e}")

    async def execute_skill(self, skill_name: str, session_id: str, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        if skill_name not in self.skills:
            raise ValueError(f"Skill '{skill_name}' no registrado.")
        
        skill = self.skills[skill_name]
        
        # Enriquecer contexto para el skill
        full_context = {
            **context,
            "llm_client": self.llm,
            "rag_engine": self.rag,
            "profile": self.profile
        }
        
        return await skill.execute(session_id, params, full_context)

    async def execute_workflow(self, workflow_name: str, session_id: str, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta una secuencia de skills organizada como workflow"""
        logger.info(f"🔄 Iniciando workflow: {workflow_name} para sesión {session_id}")
        
        if workflow_name == "full_business_plan":
            # 1. Market Research
            market_data = await self.execute_skill(
                "market_research", 
                session_id, 
                params={"industry": session_data["project_config"]["industry"], "location": session_data["project_config"]["region"]},
                context={"locked_fields": session_data["locked_fields"]}
            )
            
            # En un workflow real, aquí se encadenarían más skills (finanzas, etc.)
            return {"status": "completed", "stages": ["market_research"], "data": market_data}
            
        return {"error": "Workflow no definido"}
