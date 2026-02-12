#!/bin/bash
echo "🧪 Starting Deconstructor Library (Port 8001)..."
source venv/bin/activate
uvicorn src.decon_app.main:app --host 0.0.0.0 --port 8001 --reload
