#!/bin/bash
set -e
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

echo "🧪 RUNNING REALITY ENGINE LABS (LINUX)..."
echo "================================"
echo ""

echo "[1/3] Running Lab 01 (Binaural Check)..."
python src/labs/lab_01_audio_binaural.py

echo ""
echo "[2/3] Running Lab 02 (Voice Mock)..."
python src/labs/lab_02_voice_tts.py

echo ""
echo "[3/3] Running Lab 03 (Full Chain Session)..."
python src/labs/lab_03_full_chain.py

echo ""
echo "[4/4] Running Lab 02c (Chatterbox High-Fidelity RTX)..."
python src/labs/lab_02c_voice_chatterbox.py

echo ""
echo "[5/5] Running Lab 04 (Session Engine Integration)..."
python src/labs/lab_04_session_engine.py

echo ""
echo "[6/6] Running Lab 06 (Full Experience - Interactive)..."
# Solo ejecutar si es interactivo
python src/labs/lab_06_full_experience.py

echo ""
echo "✅ ALL LABS COMPLETED."
echo "📂 Opening Output Folder..."

# Create directory if it doesn't exist
mkdir -p storage/sessions

# Open folder
xdg-open storage/sessions 2>/dev/null || echo "Output directory: $(pwd)/storage/sessions"

echo "Press Enter to exit..."
read
