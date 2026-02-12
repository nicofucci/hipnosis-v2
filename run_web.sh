#!/bin/bash

# Ensure we are in the script's directory (Hipnosis root)
cd "$(dirname "$0")"

echo "🔮 HIPNOSIS WEAVER v1.0"
echo "======================="
echo "Iniciando servidor de realidad..."

# Check venv
if [ ! -d "venv" ]; then
    echo "❌ Error: venv no encontrado. Ejecuta setup primero."
    exit 1
fi

# Run Uvicorn (FastAPI)
# Host 0.0.0.0 to allow external access if needed, or localhost.
# Recho "=== INICIANDO HIPNOSIS CON FRECUENCIAS (v1.1) ==="
echo "Modo: Producción (Host de Red)"
echo "Accede en tu navegador: http://localhost:8888"
echo "Para detener, presiona CTRL+C"

# ENV VARS for CUDA
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

./venv/bin/uvicorn src.web.main:app --host 0.0.0.0 --port 8888 --reload > server.log 2>&1
