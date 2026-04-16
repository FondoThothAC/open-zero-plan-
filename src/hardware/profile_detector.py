# src/hardware/profile_detector.py
import psutil
import platform
import os
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class HardwareProfiler:
    def detect(self) -> Dict[str, Any]:
        ram_gb = round(psutil.virtual_memory().total / (1024**3), 1)
        cores = psutil.cpu_count(logical=True)
        system = platform.system()
        arch = platform.machine()
        is_apple_silicon = system == "Darwin" and arch in ("arm64", "aarch64")
        vram_gb = self._detect_vram()
        
        return {
            "ram_gb": ram_gb,
            "cores": cores,
            "vram_gb": vram_gb,
            "is_apple_silicon": is_apple_silicon,
            "system": system
        }

    def _detect_vram(self) -> float:
        try:
            import torch
            if torch.cuda.is_available():
                return round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 1)
        except ImportError: pass
        return 0.0

    def select_profile(self, hw: Dict[str, Any], profiles_dir: str = "profiles") -> Dict[str, Any]:
        ram, vram, apple = hw["ram_gb"], hw["vram_gb"], hw["is_apple_silicon"]
        
        if apple and ram <= 8: return self._load("mac_neo_8gb.json", profiles_dir)
        if apple and ram <= 16: return self._load("mac_16gb.json", profiles_dir) # Ajustado para coincidir con perfiles creados
        if vram >= 10: return self._load("rtx_a2000.json", profiles_dir) # Ajustado
        if ram >= 24: return self._load("cloud_enterprise.json", profiles_dir) # Ajustado
        return self._load("mac_8gb.json", profiles_dir)

    def _load(self, filename: str, dir_path: str) -> Dict[str, Any]:
        # Si dir_path no es absoluto, intentar localizarlo relativo a la raíz
        if not os.path.isabs(dir_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            abs_dir_path = os.path.join(base_dir, dir_path)
        else:
            abs_dir_path = dir_path
            
        path = os.path.join(abs_dir_path, filename)
        try:
            with open(path, 'r') as f:
                profile = json.load(f)
            logger.info(f"✅ Perfil cargado: {filename}")
            return profile
        except FileNotFoundError:
            logger.warning(f"⚠️ Perfil {filename} no encontrado en {path}. Usando fallback.")
            return {"name": "fallback", "ram_threshold": 8, "models": {"structured": "qwen2.5:1.5b", "prose": "gemma2:2b"}}

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    profiler = HardwareProfiler()
    hw = profiler.detect()
    profile = profiler.select_profile(hw)
    print(json.dumps({"hardware": hw, "active_profile": profile}, indent=2))
