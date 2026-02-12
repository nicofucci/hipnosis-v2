#!/bin/bash
# DECONSTRUCTOR — GOLD ARCHITECTURE
# Launch script for the Deconstructor App (Port 8003)
cd "$(dirname "$0")"
source venv/bin/activate 2>/dev/null || true
echo "🔬 Starting Deconstructor — Gold Architecture on port 8003..."
python -m src.deconstructor.app
