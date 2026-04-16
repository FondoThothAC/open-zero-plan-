import shutil,json,hashlib,os,logging;from pathlib import Path;from datetime import datetime,timedelta
logger=logging.getLogger(__name__)
class BackupManager:
    def __init__(self,dir:str="data/backups",retention:int=7):
        self.dir,self.ret=Path(dir),retention;self.dir.mkdir(parents=True,exist_ok=True)
        self.paths=["src/skills/","src/gateway/","profiles/",".env.zeroclaw","docker-compose.yml"]
    def snapshot(self,label="auto")->str:
        ts=datetime.now().strftime("%Y%m%d_%H%M%S");snap=self.dir/f"zc_{label}_{ts}";snap.mkdir(exist_ok=True);mf={"ts":ts,"files":{},"checksums":{}}
        for p in self.paths:
            src,dst=Path(p),snap/p
            if src.exists():
                if src.is_file():
                    shutil.copy2(src,dst)
                    mf["files"][p]="file"
                    mf["checksums"][p]=self._sha(src)
                else:
                    shutil.copytree(src,dst,dirs_exist_ok=True)
                    mf["files"][p]="dir"
                    mf["checksums"][p]=self._sha(src)
        with open(snap/"manifest.json","w")as f:json.dump(mf,f,indent=2);self._cleanup();logger.info(f"📦 Snapshot: {snap.name}");return snap.name
    def restore(self,name:str,dry=False)->bool:
        snap,mf=self.dir/name,self.dir/name/"manifest.json";if not mf.exists():return False
        with open(mf)as f:m=json.load(f)
        if not dry:
            for p in m["files"]:
                src,dst=snap/p,Path(p)
                if m["files"][p]=="file":shutil.copy2(src,dst)
                else:shutil.rmtree(dst,ignore_errors=True);shutil.copytree(src,dst)
        return True
    def _sha(self,p:Path)->str:
        if p.is_file(): return hashlib.sha256(p.read_bytes()).hexdigest()
        return hashlib.sha256(str(p).encode()).hexdigest() # Simplificado para carpetas
    def _cleanup(self):
        for d in self.dir.iterdir():
            if d.is_dir() and d.name.startswith("zc_"):
                try:
                    parts = d.name.split("_")
                    ts_str = parts[-2] + "_" + parts[-1]
                    ts = datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
                    if datetime.now()-ts > timedelta(days=self.ret):shutil.rmtree(d)
                except:pass
