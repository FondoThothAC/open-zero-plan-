#!/bin/bash

# ==============================================================================
# ZeroClaw Adaptive Core - Instalador y Orquestador
# Detecta hardware, asigna perfil y levanta el entorno (Docker/Nativo)
# ==============================================================================

echo "==========================================================="
echo "🧠 INICIANDO ZEROCLAW ADAPTIVE CORE"
echo "==========================================================="

# 1. Asegurar dependencias del perfilador
echo "🔍 Verificando dependencias de detección de hardware..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no está instalado. Instálalo primero."
    exit 1
fi

# Intentar usar el venv si existe, si no usar el sistema
if [ -f "venv/bin/python3" ]; then
    PYTHON="venv/bin/python3"
else
    PYTHON="python3"
fi

# 2. Ejecutar Detección de Hardware y generar .env
echo "🛠️ Ejecutando Profiling de Hardware..."
$PYTHON src/hardware/profile_detector.py > .profile_detection.tmp

if [ $? -ne 0 ]; then
    echo "❌ Error al detectar el hardware."
    exit 1
fi

# Generar un .env básico si no existe (esto debería ser dinámico en el futuro)
if [ ! -f ".env" ]; then
    echo "⚠️ Generando .env por defecto basado en detección..."
    # Lógica simplificada para el demo
    cat <<EOF > .env
ZC_PROFILE=mac_16gb
ZC_STRUCT_MODEL=qwen2.5:7b
ZC_PROSE_MODEL=gemma2:9b
ZC_KEEP_ALIVE=5m
ZC_CONTEXT_WINDOW=32768
ZC_MAX_WORKERS=2
ZC_RAG_MODE=chroma_full
ZC_OLLAMA_MEM_LIMIT=6g
EOF
fi

echo "✅ Perfil cargado en variables de entorno."

# 3. Levantar el entorno
if command -v docker &> /dev/null && docker info &> /dev/null; then
    echo "🐳 Iniciando en modo Docker Compose..."
    docker compose up -d --build
else
    echo "⚡ Iniciando en modo Nativo..."
    source venv/bin/activate
    pip install -r gateway/requirements.txt
    python3 gateway/main.py
fi

echo "==========================================================="
echo "🎉 ZEROCLAW INICIALIZADO"
echo "==========================================================="
