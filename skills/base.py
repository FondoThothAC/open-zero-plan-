# skills/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class ZeroClawSkill(ABC):
    @property
    @abstractmethod
    def metadata(self) -> dict:
        pass

    @abstractmethod
    async def execute(self, session_id: str, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def validate_locks(self, ai_output: Dict[str, Any], locked_fields: Dict[str, Any]) -> Dict[str, Any]:
        """Asegura que los campos bloqueados por el usuario no sean sobrescritos por la IA."""
        for key, value in locked_fields.items():
            if key in ai_output:
                ai_output[key] = value
        return ai_output
