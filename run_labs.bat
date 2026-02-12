@echo off
echo 🧪 RUNNING REALITY ENGINE LABS...
echo ================================

echo.
echo [1/3] Running Lab 01 (Binaural Check)...
call venv\Scripts\python src\labs\lab_01_audio_binaural.py

echo.
echo [2/3] Running Lab 02 (Voice Mock)...
call venv\Scripts\python src\labs\lab_02_voice_tts.py

echo.
echo [3/3] Running Lab 03 (Full Chain Session)...
call venv\Scripts\python src\labs\lab_03_full_chain.py

echo.
echo ✅ ALL LABS COMPLETED.
echo 📂 Opening Output Folder...
explorer storage\sessions
pause
