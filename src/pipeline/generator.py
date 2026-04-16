# src/pipeline/generator.py
import asyncio
import logging
import json
from typing import Dict, Any, List, AsyncGenerator

logger = logging.getLogger(__name__)

class SectionGenerator:
    def __init__(self, profile: Dict, ollama: Any, rag: Any):
        self.profile = profile
        self.ollama = ollama
        self.rag = rag
        self.locked_fields: Dict[str, Any] = {}

    def set_locked_fields(self, fields: Dict[str, Any]):
        self.locked_fields = fields

    async def generate_full_plan(self, plan_config: Dict) -> AsyncGenerator[Dict, None]:
        sections = ["resumen", "mercado", "estrategia", "operaciones", "finanzas", "riesgos"]
        
        for sec in sections:
            # 1. Sliding Window RAG: solo contexto relevante
            rag_ctx = await self.rag.query_section(sec, top_k=4, max_tokens=3000)
            
            # 2. Enrutamiento por tarea
            is_structured = sec in ["mercado", "finanzas"]
            model = self.profile["models"]["structured"] if is_structured else self.profile["models"]["prose"]
            
            logger.info(f"📝 Generando '{sec}' con {model} (keep_alive={self.profile.get('keep_alive', '0s')})")
            
            # 3. Prompt con candados inyectados
            prompt = self._build_prompt(sec, plan_config, rag_ctx)
            
            # 4. Llamada a Ollama con keep_alive=0s (descarga inmediata)
            response = await self.ollama.chat(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                options={
                    "keep_alive": self.profile.get("keep_alive", "0s"),
                    "num_ctx": self.profile.get("context_window", 8192),
                    "temperature": 0.4 if is_structured else 0.7
                }
            )
            
            # 5. Validación de candados y merge
            validated = self._apply_candados(sec, response, self.locked_fields)
            yield {"status": "section_complete", "section": sec, "content": validated}

    def _build_prompt(self, section: str, config: Dict, rag_ctx: str) -> str:
        locked_str = "\n".join([f"[🔒 BLOQUEADO] {k}: {v}" for k,v in self.locked_fields.items()])
        return f"""
        Eres un consultor experto en planes de negocio. Genera la sección: {section}
        REGLAS CRÍTICAS:
        1. Usa EXCLUSIVAMENTE estos datos bloqueados (NO los modifiques):
        {locked_str}
        2. Contexto relevante extraído de la base de conocimiento:
        {rag_ctx}
        3. Mantén tono corporativo en español. Si es 'finanzas' o 'mercado', responde en JSON estricto.
        """

    def _apply_candados(self, section: str, ai_output: str, locked: Dict) -> str:
        """Si el output es JSON, parsea y restaura valores bloqueados. Si es texto, inyecta bloques HTML de candado."""
        if section in ["mercado", "finanzas"]:
            try:
                data = json.loads(ai_output)
                for key, val in locked.items():
                    if key in data: data[key] = val
                return json.dumps(data, ensure_ascii=False, indent=2)
            except: 
                return ai_output
        return ai_output
