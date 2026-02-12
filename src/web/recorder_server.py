import os
import signal
import subprocess
import time
import asyncio
import logging
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AudioRecorder")

app = FastAPI(title="Reality Engine - Recorder Hub")

# Paths
CWD = os.getcwd()
BASE_STORAGE = os.path.join(CWD, "storage", "recordings")
ADB_BIN = os.path.join(CWD, "platform-tools", "adb")
SNDCPY_APK = os.path.join(CWD, "sndcpy.apk")
SNDCPY_PORT = 28200
SERIAL = "58221FDCQ004D9"

os.makedirs(BASE_STORAGE, exist_ok=True)

# State
class RecorderState:
    def __init__(self):
        self.process: Optional[subprocess.Popen] = None
        self.start_time: Optional[float] = None
        self.current_filename: Optional[str] = None

state = RecorderState()

# Mount Static & Templates
# We reuse the existing ones
app.mount("/static", StaticFiles(directory="src/web/static"), name="static")
templates = Jinja2Templates(directory="src/web/templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("recorder.html", {"request": request})

@app.get("/status")
async def get_status():
    is_recording = state.process is not None and state.process.poll() is None
    duration = 0
    if is_recording and state.start_time:
        duration = int(time.time() - state.start_time)
    
    return {
        "status": "recording" if is_recording else "idle",
        "duration": duration,
        "filename": state.current_filename
    }

@app.post("/start")
async def start_recording():
    if state.process and state.process.poll() is None:
        return JSONResponse({"status": "error", "message": "Already recording"}, status_code=400)

    try:
        # 1. Ensure device is ready
        subprocess.run([ADB_BIN, "-s", SERIAL, "wait-for-device"], check=True)
        
        # 2. Install/Start sndcpy
        # Using check=False for install as it might already be there
        subprocess.run([ADB_BIN, "-s", SERIAL, "install", "-t", "-r", "-g", SNDCPY_APK], capture_output=True)
        subprocess.run([ADB_BIN, "-s", SERIAL, "shell", "appops", "set", "com.rom1v.sndcpy", "PROJECT_MEDIA", "allow"], check=True)
        subprocess.run([ADB_BIN, "-s", SERIAL, "forward", f"tcp:{SNDCPY_PORT}", "localabstract:sndcpy"], check=True)
        subprocess.run([ADB_BIN, "-s", SERIAL, "shell", "am", "start", "com.rom1v.sndcpy/.MainActivity"], check=True)
        
        # Give it a moment to start
        await asyncio.sleep(2)

        # 3. Start FFmpeg
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        state.current_filename = f"session_{timestamp}.wav"
        file_path = os.path.join(BASE_STORAGE, state.current_filename)
        
        # Command to record
        cmd = [
            "ffmpeg", "-y",
            "-f", "s16le", "-ar", "48000", "-ac", "2",
            "-i", f"tcp://localhost:{SNDCPY_PORT}",
            file_path
        ]
        
        state.process = subprocess.Popen(cmd, preexec_fn=os.setsid)
        state.start_time = time.time()
        
        logger.info(f"Started recording to {file_path}")
        return {"status": "success", "filename": state.current_filename}

    except Exception as e:
        logger.error(f"Failed to start recording: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/stop")
async def stop_recording():
    if not state.process or state.process.poll() is not None:
        return JSONResponse({"status": "error", "message": "Not recording"}, status_code=400)

    try:
        # Gracefully stop ffmpeg
        os.killpg(os.getpgid(state.process.pid), signal.SIGINT)
        state.process.wait(timeout=5)
        
        wav_path = os.path.join(BASE_STORAGE, state.current_filename)
        
        # No conversion needed, already WAV
        
        logger.info(f"Stopped recording: {wav_path}")
        
        result = {
            "status": "success",
            "wav_file": state.current_filename,
            "flac_file": None
        }
        
        state.process = None
        state.start_time = None
        state.current_filename = None
        
        return result

    except Exception as e:
        logger.error(f"Failed to stop recording: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/list")
async def list_recordings():
    files = []
    if os.path.exists(BASE_STORAGE):
        for f in os.listdir(BASE_STORAGE):
            if f.endswith(".wav"):
                path = os.path.join(BASE_STORAGE, f)
                files.append({
                    "name": f,
                    "size": round(os.path.getsize(path) / (1024 * 1024), 2),
                    "time": time.ctime(os.path.getctime(path))
                })
    # Sort by newest
    files.sort(key=lambda x: x['time'], reverse=True)
    return files

@app.get("/download/{filename}")
async def download_file(filename: str):
    path = os.path.join(BASE_STORAGE, filename)
    if os.path.exists(path):
        return FileResponse(path, filename=filename)
    raise HTTPException(status_code=404)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
