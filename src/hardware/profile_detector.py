import platform,psutil,subprocess,json;from pathlib import Path
class HardwareProfiler:
    PROFILES_DIR=Path("profiles")
    def detect(self):
        info={"os":platform.system().lower(),"arch":platform.machine().lower(),"ram_gb":round(psutil.virtual_memory().total/(1024**3),2),"cpu_cores":psutil.cpu_count(logical=True),"has_metal":False,"has_cuda":False,"vram_gb":0.0}
        if info["os"]=="darwin":
            try:
                # Detección de Apple Silicon para Metal
                brand = subprocess.check_output(["sysctl","-n","machdep.cpu.brand_string"],text=True)
                if"Apple" in brand or "M1" in brand or "M2" in brand or "M4" in brand:
                    info["has_metal"]=True
            except:pass
        try:
            out=subprocess.check_output(["nvidia-smi","--query-gpu=memory.total","--format=csv,noheader,nounits"],text=True)
            info["has_cuda"]=True;info["vram_gb"]=round(float(out.strip())/1024,2)
        except:pass
        return info
    def select_profile(self,hw):
        ram,vram,metal,arch=hw["ram_gb"],hw["vram_gb"],hw["has_metal"],hw["arch"]
        if"linux"in hw["os"]and ram>=20 and arch in("aarch64","arm64"):return self._load("oracle_cloud_24gb.json")
        if vram>=10:return self._load("rtx_a2000_12gb.json")
        if metal and ram>=15:return self._load("mac_m_series_16gb.json")
        if metal and ram<10:return self._load("mac_neo_8gb.json")
        if arch in("x86_64","amd64")and ram<=8:return self._load("mac_mini_2012.json")
        return self._load("mac_neo_8gb.json")
    def _load(self,fname):
        try:
            with open(self.PROFILES_DIR/fname,"r",encoding="utf-8")as f:return json.load(f)
        except:return{"name":"fallback","runtime":"native","models":{"structured":"qwen2.5:1.5b","prose":"gemma2:2b"},"keep_alive":"0s","max_workers":1,"context_window":4096,"rag_mode":"sqlite_fts","cloud_fallback":True}
    def generate_env(self,profile,hw,out=".env.zeroclaw"):
        v={"ZC_PROFILE":profile["name"],"ZC_STRUCT_MODEL":profile["models"]["structured"],"ZC_PROSE_MODEL":profile["models"]["prose"],"ZC_KEEP_ALIVE":profile.get("keep_alive","0s"),"ZC_CONTEXT_WINDOW":str(profile.get("context_window",8192)),"ZC_MAX_WORKERS":str(profile.get("max_workers",1)),"ZC_RAG_MODE":profile.get("rag_mode","chroma_light"),"ZC_CLOUD_FALLBACK":str(profile.get("cloud_fallback",False)).lower(),"ZC_OLLAMA_MEM_LIMIT":f"{max(2,int(hw['ram_gb']//2))}g","ZC_GATEWAY_MEM_LIMIT":f"{max(1,int(hw['ram_gb']//4))}g","ZC_GPU_COUNT":"1"if hw["has_cuda"]else"0","ZC_RUNTIME":profile.get("runtime","docker")}
        with open(out,"w")as f:f.writelines(f"{k}={v}\n"for k,v in v.items())
        return v
if __name__=="__main__":
    hp=HardwareProfiler();hw=hp.detect();p=hp.select_profile(hw);hp.generate_env(p,hw)
    print(json.dumps({"hardware":hw,"selected_profile":p.get("name"),"profile_details":p},indent=2))
