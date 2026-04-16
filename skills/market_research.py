# skills/market_research.py
from .base import ZeroClawSkill
from typing import Dict, Any
import json
import logging

class MarketResearchSkill(ZeroClawSkill):
    
    @property
    def metadata(self) -> dict:
        return {
            "name": "MarketResearch",
            "version": "2.0",
            "description": "Investiga la industria y competidores respetando los candados del usuario."
        }

    async def execute(self, session_id: str, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        logging.info(f"🔍 Iniciando MarketResearch para sesión {session_id}")
        
        # 1. Extraemos los recursos inyectados
        llm = context.get('llm_client')
        locked_fields = context.get('locked_fields', {})
        
        # 2. Armamos el prompt asegurando que la IA conozca los candados
        prompt = self._build_prompt(params, locked_fields)
        
        # 3. Llamada al modelo local
        try:
            # Simulamos o usamos el cliente de LLM inyectado
            ai_response_text = await llm.chat(prompt)
            # Intentar extraer JSON si el cliente no lo hace
            try:
                ai_response = json.loads(ai_response_text)
            except:
                ai_response = {"raw": ai_response_text}
            
            # 4. LA REGLA DE ORO: Filtro de candados
            final_data = self.validate_locks(ai_response, locked_fields)
            return final_data
            
        except Exception as e:
            logging.error(f"❌ Error en MarketResearch: {str(e)}")
            return {"error": "Fallo en inferencia", "partial_data": locked_fields}

    def _build_prompt(self, params: dict, locked_fields: dict) -> str:
        industry = params.get('industry', 'general')
        location = params.get('location', 'México')
        locks_text = ""
        if locked_fields:
            locks_text = "LEYES INMUTABLES DEL USUARIO (NO CAMBIAR):\n"
            for key, value in locked_fields.items():
                locks_text += f"- {key}: {value}\n"

        return f"""
        Eres un analista de negocios experto. Tu tarea es generar la sección de 'Estudio de Mercado'
        para un nuevo negocio en la industria de {industry} ubicado en {location}.

        {locks_text}

        Basado en las leyes inmutables anteriores, genera los siguientes datos faltantes. 
        Tu respuesta DEBE ser un JSON válido con la siguiente estructura exacta:
        {{
            "target_audience": "Describe el público si no está bloqueado",
            "market_size_estimation": "Estimación del mercado en MXN",
            "top_3_competitors": ["Comp 1", "Comp 2", "Comp 3"],
            "swot_analysis": {{
                "strengths": ["..."],
                "weaknesses": ["..."],
                "opportunities": ["..."],
                "threats": ["..."]
            }}
        """

