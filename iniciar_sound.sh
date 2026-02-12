#!/bin/bash

# Script central de inicio para la Plataforma Hipnosis
# Uso: ./iniciar_sound.sh

cd "$(dirname "$0")"

echo "🚀 INICIANDO TODOS LOS SERVICIOS DE HIPNOSIS..."
echo "============================================="

# 1. Matar procesos previos en estos puertos para evitar conflictos
fuser -k 8888/tcp 2>/dev/null
fuser -k 8001/tcp 2>/dev/null

echo "✅ Limpieza de puertos completada."

# 2. Iniciar Deconstructor App (Puerto 8001)
echo "📡 Levantando Deconstructor App (Puerto 8001)..."
nohup ./run_decon_app.sh > decon_app_startup.log 2>&1 &
DECON_PID=$!

# 3. Iniciar Weaver Web App (Puerto 8888)
echo "🌐 Levantando Hipnosis Weaver (Puerto 8888)..."
nohup ./run_web.sh > weaver_startup.log 2>&1 &
WEAVER_PID=$!

sleep 2

echo ""
echo "📱 SERVICIOS ACTIVOS:"
echo "-------------------"
echo "👉 Deconstructor: http://localhost:8001"
echo "👉 Web Weaver:    http://localhost:8888"
echo ""
echo "Logs guardados en 'decon_app_startup.log' y 'weaver_startup.log'."
echo "Para detener todo, puedes usar: fuser -k 8001/tcp 8888/tcp"
echo "============================================="
