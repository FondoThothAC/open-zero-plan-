import platform
import psutil
import json
import subprocess
import os
import logging

logger = logging.getLogger(__name__)

class HardwareProfileManager:
    def __init__(self, profiles_dir=None):
        if profiles_dir is None:
            # Intentar localizar profiles relativo a la raíz del proyecto
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.profiles_dir = os.path.join(base_dir, "profiles")
        else:
            self.profiles_dir = profiles_dir
        
        self.system_info = self._sniff_hardware()
        self.active_profile = self._determine_profile()

    def _sniff_hardware(self):
        info = {
            "os": platform.system().lower(),
            "arch": platform.machine().lower(),
            "ram_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "has_metal": False,
            "has_cuda": False,
            "vram_gb": 0
        }

        if info["os"] == "darwin":
            try:
                sys_profiler = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"]).decode().strip()
                if "Apple" in sys_profiler:
                    info["has_metal"] = True
            except: pass
                
        try:
            nvidia_smi = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], stderr=subprocess.DEVNULL).decode().strip()
            info["has_cuda"] = True
            info["vram_gb"] = round(int(nvidia_smi) / 1024, 2)
        except: pass

        return info

    def _determine_profile(self):
        arch = self.system_info["arch"]
        ram = self.system_info["ram_gb"]
        
        if "linux" in self.system_info["os"] and ram >= 20 and arch in ['aarch64', 'arm64']:
            return self._load_json("cloud_enterprise.json")
        if self.system_info["has_cuda"] and self.system_info["vram_gb"] >= 10:
            return self._load_json("rtx_a2000.json")
        if self.system_info["has_metal"] and ram >= 15:
            return self._load_json("mac_16gb.json")
        if self.system_info["has_metal"] and ram < 10:
            return self._load_json("mac_8gb.json")
        if arch in ['x86_64', 'amd64'] and ram <= 8:
            return self._load_json("mac_mini_2012.json")

        return self._load_json("mac_8gb.json") 

    def _load_json(self, filename):
        path = os.path.join(self.profiles_dir, filename)
        try:
            with open(path, 'r') as f:
                data = json.load(f)
                data["name"] = filename.replace(".json", "")
                return data
        except FileNotFoundError:
            return {"name": "fallback", "runtime": "native", "model": "qwen2.5:1.5b", "models": {"structured": "qwen2.5:1.5b", "prose": "gemma2:2b"}}

    def get_config(self):
        return self.active_profile
