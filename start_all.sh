#!/bin/bash

# ZeroClaw TOTAL Launcher v3.1 (Hardware Adaptive)

echo "🛰️ Iniciando Ecosistema ZeroClaw v3.1..."

# 1. Limpieza de puertos para evitar colisiones
echo "🧹 Limpiando puertos 3000, 3001, 3002..."
lsof -ti:3000,3001,3002 | xargs kill -9 2>/dev/null || true
sleep 1

# 2. Detección Inteligente de Hardware
echo "🔍 Detectando perfil de hardware de la Mac..."
cd "/Users/robertoeduardocelisrobles/Documents/FT Apps/Web/open-zero-plan"
./venv/bin/python3 src/hardware/profile_detector.py > /dev/null

# Cargar las variables detectadas (ZC_STRUCT_MODEL, etc)
# Nota: Como es un .env, lo parseamos manualmente para bash
if [ -f .env.zeroclaw ]; then
    export $(grep -v '^#' .env.zeroclaw | xargs)
    echo "✅ Perfil Detectado: $ZC_PROFILE"
    echo "🤖 Modelos Asignados: $ZC_STRUCT_MODEL (Estructura) | $ZC_PROSE_MODEL (Prosa)"
else
    echo "❌ Error: No se pudo generar el perfil de hardware."
    exit 1
fi

# 3. Lanzar OLLAMA si no está corriendo
if ! pgrep -x "ollama" > /dev/null; then
    echo "🧠 Despertando Ollama en segundo plano..."
    ollama serve > logs_ollama.txt 2>&1 &
    sleep 4
fi

# 4. Precargar el modelo seleccionado (el pequeño para velocidad)
echo "📥 Precargando modelo de razonamiento: $ZC_STRUCT_MODEL..."
# Usamos un prompt vacío para que Ollama cargue el modelo en memoria sin esperar input
ollama run "$ZC_STRUCT_MODEL" "/bye" > /dev/null 2>&1

# 5. Iniciar Backend (FastAPI Gateway)
echo "⚙️ Activando Gateway v2.2.1 (Puerto 3002)..."
./venv/bin/python3 -m uvicorn src.gateway.main:app --host 0.0.0.0 --port 3002 > logs_backend.txt 2>&1 &
BACKEND_PID=$!

# 6. Iniciar Frontend (Next.js)
echo "🎨 Lanzando Dashboard Midnight v3.0 (Puerto 3000)..."
cd "/Users/robertoeduardocelisrobles/Documents/FT Apps/Web/open-zero-plan/zeroclaw-ui-v3"
npm run dev &
FRONTEND_PID=$!

# Al cerrar el script, se limpia todo
trap "kill -9 $BACKEND_PID $FRONTEND_PID; exit" INT TERM EXIT

# Mantener el script vivo para ver logs si fuera necesario (o simplemente esperar)
wait
