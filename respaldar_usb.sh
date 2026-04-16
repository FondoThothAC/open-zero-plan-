#!/bin/bash

# --- CONFIGURACIÓN ---
SOURCE="/Users/robertoeduardocelisrobles/Documents/FT Apps/Web/open-zero-plan/"
DESTINATION="/Volumes/USB128/carpeta sin título/open zero plan/"

echo "🛰️ Iniciando Respaldo de Open Zero Plan v2.2.1..."

# 1. Verificar si el USB está conectado
if [ ! -d "/Volumes/USB128" ]; then
    echo "❌ Error: No se detecta el volumen USB128."
    exit 1
fi

# Crear estructura de carpetas si no existe
mkdir -p "$DESTINATION"

# 2. Ejecutar rsync con exclusiones industriales
echo "📦 Copiando código y perfiles (limpiando basura)..."
rsync -av --progress --delete \
  --exclude 'node_modules' \
  --exclude '.next' \
  --exclude 'venv' \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '.npm_cache' \
  --exclude 'data/models' \
  --exclude '.DS_Store' \
  "$SOURCE" "$DESTINATION"

echo "------------------------------------------------"
echo "✅ ¡Respaldo completado con éxito en su USB!"
echo "Ubicación: $DESTINATION"
