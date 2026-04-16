import psutil,shutil,sys;from pathlib import Path
class SystemHealthChecker:
    MIN={"ram_gb":4,"disk_gb":10,"python_version":(3,9)}
    @staticmethod
    def pre_flight_check()->dict:
        r={"passed":True,"warnings":[],"errors":[],"recommendations":[]}
        ram=psutil.virtual_memory().total/(1024**3)
        if ram<SystemHealthChecker.MIN["ram_gb"]:
            r["errors"].append(f"RAM insuficiente: {ram:.1f}GB detectados < {SystemHealthChecker.MIN['ram_gb']}GB requeridos.")
            r["passed"]=False
        elif ram<8:
            r["warnings"].append("RAM limitada detectada (8GB). Se recomienda cerrar otras aplicaciones.")
            r["recommendations"].append("Utilizar perfiles Tier 0 o Tier 1 exclusivamente.")
        
        disk=shutil.disk_usage(".").free/(1024**3)
        if disk<SystemHealthChecker.MIN["disk_gb"]:
            r["errors"].append(f"Espacio en disco bajo: {disk:.1f}GB libres < {SystemHealthChecker.MIN['disk_gb']}GB requeridos.")
            r["passed"]=False
            
        if sys.version_info < SystemHealthChecker.MIN["python_version"]:
            r["errors"].append(f"Versión de Python no compatible: {sys.version.split()[0]} < 3.9")
            r["passed"]=False
            
        if not r["passed"]:
            r["recommendations"].append("Considere ejecutar en modo nativo: ZC_RUNTIME=native si Docker no tiene recursos suficientes.")
        else:
            r["recommendations"].append("Sistema óptimo para despliegue industrial.")
            
        return r
