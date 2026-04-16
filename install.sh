#!/bin/bash
set -e
echo "🧠 ZEROCLAW ADAPTIVE CORE v2.1"
python3 -c "import psutil" 2>/dev/null || pip3 install --user psutil
python3 src/hardware/profile_detector.py > /tmp/zc_hw.json 2>/dev/null || cp profiles/mac_neo_8gb.json /tmp/zc_hw.json
python3 <<'PY'
import json,os
try:
    with open('/tmp/zc_hw.json') as f: p=json.load(f)
except:
    p={"name":"mac_neo_8gb", "models":{"structured":"qwen2.5:3b","prose":"gemma2:2b"}}

env={
    'ZC_PROFILE': p.get('selected_profile', p.get('name', 'mac_neo_8gb')),
    'ZC_STRUCT_MODEL': p.get('profile_details', p).get('models', {}).get('structured', 'qwen2.5:3b'),
    'ZC_PROSE_MODEL': p.get('profile_details', p).get('models', {}).get('prose', 'gemma2:2b'),
    'ZC_KEEP_ALIVE': p.get('profile_details', p).get('keep_alive', '0s'),
    'ZC_CONTEXT_WINDOW': str(p.get('profile_details', p).get('context_window', 8192)),
    'ZC_MAX_WORKERS': str(p.get('profile_details', p).get('max_workers', 2)),
    'ZC_RAG_MODE': p.get('profile_details', p).get('rag_mode', 'sqlite_fts'),
    'ZC_CLOUD_FALLBACK': str(p.get('profile_details', p).get('cloud_fallback', False)).lower(),
    'ZC_OLLAMA_MEM_LIMIT': f"{max(2, int(p.get('hardware', {}).get('ram_gb', 8) // 2))}g",
    'ZC_GATEWAY_MEM_LIMIT': f"{max(1, int(p.get('hardware', {}).get('ram_gb', 8) // 4))}g",
    'ZC_GPU_COUNT': '1' if p.get('hardware', {}).get('has_cuda', False) else '0',
    'ZC_RUNTIME': p.get('profile_details', p).get('runtime', 'docker')
}
with open('.env.zeroclaw', 'w') as f:
    f.writelines(f'{k}={v}\n' for k,v in env.items())
print(f"✅ Perfil: {env['ZC_PROFILE']}")
PY
cp .env.zeroclaw .env
RT=$(grep ZC_RUNTIME .env|cut -d= -f2)
if [ "$RT" = "docker" ]; then
    docker compose up -d --build && echo "🌐 http://localhost:8080 | 📡 http://localhost:3002"
elif [ "$RT" = "native" ]; then
    python3 -m venv .venv 2>/dev/null||true; source .venv/bin/activate; pip install -r requirements.txt -q; echo "➡️ uvicorn src.gateway.main:app --host 0.0.0.0 --port 3002"
fi
