@echo off
echo 🔱 REALITY ENGINE - PHASE 0 SETUP
echo =================================
echo.

echo 1. Creating Virtual Environment...
python -m venv venv
call venv\Scripts\activate

echo.
echo 2. Installing Core Dependencies (Audio/SciPy/Pydantic)...
pip install -r requirements.txt

echo.
echo 3. Installation Complete.
echo.
echo 🚀 TO RUN THE LABS:
echo    venv\Scripts\activate
echo    python src\labs\lab_01_audio_binaural.py
echo    python src\labs\lab_02_voice_tts.py
echo    python src\labs\lab_03_full_chain.py
echo.
pause
