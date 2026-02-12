@echo off
echo 🧪 REALITY ENGINE - VOICE UPGRADE
echo =================================

echo.
echo 1. Updating Dependencies (Kokoro/Edge-TTS)...
call venv\Scripts\python -m pip install -r requirements.txt

echo.
echo 2. Running High-Fidelity Voice Lab...
call venv\Scripts\python src\labs\lab_02b_voice_sota.py

echo.
echo 📂 Opening Output Folder (Listen to 'lab_02b_*.wav')...
explorer storage\sessions
pause
