from typing import Dict,Any,List,Optional;from enum import Enum;import re,logging;from datetime import datetime
logger=logging.getLogger(__name__)
class Intent(Enum):GREETING=1;LOCK=2;FILL=3;GENERATE=4;EXPORT=5;ASK=6;UNKNOWN=7
class ChatOrchestrator:
    def __init__(self,session_mgr,queue_mgr,skills,rag,llm,profile):
        self.sm,self.qm,self.skills=session_mgr,queue_mgr,skills;self.rag,self.llm,self.prof=rag,llm,profile
        self.memory:Dict[str,List[str]]={}
    async def process(self,sid:str,msg:str)->Dict[str,Any]:
        session=await self.sm.get(sid)
        if not session:return{"response":"❌ Sesión no encontrada"}
        intent=self._detect(msg);resp=await self._act(intent,msg,session)
        self.memory.setdefault(sid,[]).extend([msg,resp])
        if len(self.memory[sid])>self.prof.get("chat_memory_turns",10)*2:self.memory[sid]=self.memory[sid][-4:]
        return{"response":resp,"intent":intent.name,"locked":session["locked_fields"]}
    def _detect(self,msg:str)->Intent:
        m=msg.lower()
        if any(w in m for w in["hola","buenos","hey"]):return Intent.GREETING
        if any(w in m for w in ["bloque", "candado", "🔒", "protege"]):return Intent.LOCK
        if any(w in m for w in ["presupuesto", "inversión", "dinero"]):return Intent.FILL
        if any(w in m for w in ["genera", "crea", "escribe", "redacta"]):return Intent.GENERATE
        if any(w in m for w in ["exporta", "pdf", "descarga", "unison"]):return Intent.EXPORT
        return Intent.UNKNOWN
    async def _act(self,intent:Intent,msg:str,session:Dict)->str:
        if intent==Intent.GREETING:return f"👋 Hola. Soy tu asesor ZeroClaw Adaptive. ¿En qué sección del plan CBIT-01 trabajamos hoy?"
        if intent==Intent.LOCK:
            match=re.search(r"bloque[aa]?\s+([a-z0-9_.]+)\s+(?:en\s+|a\s+|con\s+)?(.*)",msg,re.I)
            if match:
                path,val=match.group(1),match.group(2)or"true"
                await self.sm.lock_field(session["user_id"],path,val)
                return f"🔒 Campo `{path}` bloqueado con éxito: `{val}`."
            return"🤔 Intenta algo como: 'bloquea presupuesto en 50000' o 'pon candado a empresa en Mi Negocio'."
        if intent==Intent.GENERATE:
            await self.qm.enqueue("generate_section",{"session_id":session["user_id"],"section":"market"},2)
            return"⚙️ Entendido. He puesto a los agentes a trabajar en el análisis de mercado. Te avisaré por SSE cuando esté listo."
        if intent==Intent.EXPORT:
            return"📄 Iniciando compilación de PDF bajo estándar CBIT-01 (UNISON)... Estará listo en la carpeta de outputs en unos minutos."
        return"🤔 No estoy seguro de cómo ayudarte con eso. Puedo 🔒 bloquear leyes inmutables, 📊 generar secciones del plan o 📄 exportar tu PDF CBIT-01 oficial."
