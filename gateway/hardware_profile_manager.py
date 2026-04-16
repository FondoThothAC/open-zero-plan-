import platform
import psutil
import json
import subprocess
import os

class HardwareProfileManager:
    def __init__(self, profiles_dir="profiles"):
        # Adjusting profiles_dir if it's not found in current directory
        if not os.path.exists(profiles_dir):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.profiles_dir = os.path.join(base_dir, "profiles")
        else:
            self.profiles_dir = profiles_dir
        
        self.system_info = self._sniff_hardware()
        self.active_profile = self._determine_profile()

    def _sniff_hardware(self):
        """Detecta los recursos físicos reales de la máquina."""
        info = {
            "os": platform.system().lower(),
            "arch": platform.machine().lower(), # amd64, x86_64, arm64, aarch64
            "ram_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "has_metal": False,
            "has_cuda": False,
            "vram_gb": 0
        }

        # Detección de Apple Silicon (M1/M2/M4) vs Intel
        if info["os"] == "darwin":
            try:
                # Verifica si el chip es de Apple
                sys_profiler = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"]).decode().strip()
                if "Apple" in sys_profiler:
                    info["has_metal"] = True
            except:
                pass
                
        # Detección de CUDA (Windows/Linux con RTX)
        try:
            nvidia_smi = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"]).decode().strip()
            info["has_cuda"] = True
            info["vram_gb"] = round(int(nvidia_smi) / 1024, 2)
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass

        return info

    def _determine_profile(self):
        """Asigna el perfil del SDD basado en los recursos detectados."""
        arch = self.system_info["arch"]
        ram = self.system_info["ram_gb"]
        
        # Tier 4: Servidor Cloud (Ej. Oracle Ampere ARM 24GB)
        if "linux" in self.system_info["os"] and ram >= 20 and arch in ['aarch64', 'arm64']:
            return self._load_json("cloud_enterprise.json")
            
        # Tier 3: Workstation con GPU Dedicada (Ej. RTX A2000)
        if self.system_info["has_cuda"] and self.system_info["vram_gb"] >= 10:
            return self._load_json("rtx_a2000.json")
            
        # Tier 2: Apple Silicon Avanzado (16GB RAM)
        if self.system_info["has_metal"] and ram >= 15:
            return self._load_json("mac_16gb.json") # Puedes crear este perfil
            
        # Tier 1: Apple Silicon Básico (8GB RAM)
        if self.system_info["has_metal"] and ram < 10:
            return self._load_json("mac_8gb.json")
            
        # Tier 0: Equipos Legacy (Intel amd64/x86_64, baja RAM)
        if arch in ['x86_64', 'amd64'] and ram <= 8:
            return self._load_json("mac_mini_2012.json")

        # Fallback seguro por defecto
        return self._load_json("mac_8gb.json") 

    def _load_json(self, filename):
        path = os.path.join(self.profiles_dir, filename)
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Retorna un perfil de supervivencia si falta el archivo
            print(f"Warning: Profile {filename} not found at {path}. Using survivor profile.")
            return {"runtime": "native", "model": "qwen2.5:1.5b", "max_workers": 1, "rag_mode": "sqlite_fts"}

    def get_config(self):
        return self.active_profile

# Bloque de prueba
if __name__ == "__main__":
    hpm = HardwareProfileManager()
    print("🖥️ Hardware Detectado:", hpm.system_info)
    print("⚙️ Perfil Asignado:", hpm.active_profile["model"], "| Runtime:", hpm.active_profile["runtime"])
