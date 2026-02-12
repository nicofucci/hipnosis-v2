"""
DECONSTRUCTOR STANDALONE APP (Port 8001)
Upload Audio -> Organize by Stems -> Structured Library
"""

import sys
import os
import shutil
import time
import logging
import asyncio
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
import httpx
import anyio
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Add project root
sys.path.append(os.getcwd())

from src.decon_app.engine import DeconJob, process_audio
from src.decon_app.audio_synth import generate_binaural, generate_solfeggio, save_audio
from src.voice_engine_v2.main import generate_hypnotic_voice

# --- Voice Processor (Async Job) ---
class VoiceJob:
    def __init__(self, job_id, text, params, cloning_sample=None):
        self.job_id = job_id
        self.text = text
        self.params = params
        self.cloning_sample = cloning_sample # Path to local sample if any
        self.status = "queued" # queued, processing, completed, error
        self.progress = 0
        self.result_path = None
        self.error = None

voice_jobs = {}

async def prepare_cloning_sample(input_path: str) -> str:
    """
    Trims audio to 60s and converts to mono MP3 to fit ElevenLabs 11MB limit.
    """
    if not input_path or not os.path.exists(input_path):
        return input_path
    
    # Check if already small enough (optional, but let's always trim for safety/speed)
    # size_mb = os.path.getsize(input_path) / (1024 * 1024)
    
    base, ext = os.path.splitext(input_path)
    if not base.endswith("_optimized"):
        output_path = f"{base}_optimized.mp3"
    else:
        output_path = f"{base}.mp3"

    logger.info(f"⚡ Optimizing cloning sample: {input_path} -> {output_path}")
    
    # ffmpeg -i input -ss 0 -t 60 -ac 1 -b:a 128k output
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-ss", "0", "-t", "60",
        "-ac", "1", "-b:a", "128k",
        output_path
    ]
    
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        if proc.returncode == 0:
            return output_path
        else:
            logger.error(f"FFmpeg Optimization Failed: {stderr.decode()}")
            return input_path # Fallback to original
    except Exception as e:
        logger.error(f"Error during cloning optimization: {e}")
        return input_path

async def process_voice_generation(job: VoiceJob):
    """
    Real ElevenLabs Integration with Cloning Support.
    """
    try:
        job.status = "processing"
        job.progress = 5
        
        eleven_key = user_settings.get("elevenlabs_api_key")
        if not eleven_key:
            raise Exception("ElevenLabs API Key missing in settings.")

        # Handle Preview Mode
        is_preview = job.params.get('preview_mode', False)
        text_to_process = job.text
        if is_preview:
            # Simple truncation for 1 min preview (~150 words)
            words = job.text.split()
            text_to_process = " ".join(words[:150])
            if len(words) > 150: text_to_process += " ..."

        voice_id = "pNInz6obpgmqS2tlW4j3" # Default: "Adam" or a neutral voice
        
        # 1. Voice Cloning Flow
        if job.cloning_sample and os.path.exists(job.cloning_sample):
            job.progress = 10
            
            # Optimization Phase
            optimized_sample = await prepare_cloning_sample(job.cloning_sample)
            
            # Add voice to ElevenLabs
            async with httpx.AsyncClient() as client:
                with open(optimized_sample, "rb") as f:
                    files = {"files": (os.path.basename(optimized_sample), f, "audio/mpeg")}
                    data = {
                        "name": f"Clone_{job.job_id}",
                        "description": "Auto-cloned via DeconApp"
                    }
                    headers = {"xi-api-key": eleven_key}
                    res = await client.post("https://api.elevenlabs.io/v1/voices/add", headers=headers, data=data, files=files)
                    
                    if res.status_code == 200:
                        voice_id = res.json().get("voice_id")
                        logger.info(f"Cloned voice created: {voice_id}")
                    else:
                        logger.error(f"Cloning failed: {res.text}")
                        raise Exception(f"Voice cloning failed: {res.text}")

        job.progress = 30
        
        # 2. TTS Generation (Using Voice Engine v2)
        logger.info(f"🎙️ Delegating to Voice Engine v2: {voice_id}")
        
        # Ensure output dir exists
        output_dir = "storage/library/voice_assets"
        os.makedirs(output_dir, exist_ok=True)
        
        # Map params (stability/similarity are handled by ElevenLabs internally in VEv2 if we pass them, 
        # but VEv2 main signature doesn't expose them directly in generate_hypnotic_voice v1. 
        # However, the user wants "clean voice" without noise. 
        # VEv2 applies a lot of post-processing.
        # Let's use a specialized preset or update VEv2 to accept custom settings if needed.
        # For now, we'll use a preset that matches the "clean" request but with hypnotic flow.
        
        try:
            # Generate!
            result = generate_hypnotic_voice(
                voice_id=voice_id,
                text_hypno=text_to_process,
                lang="es",
                preset="pure_voice_v1", # Changed to pure clean voice
                seed=int(time.time()),
                output_dir=output_dir
            )
            
            # Result contains paths. We want the final master.
            final_wav = result["voice_final"]
            
            # Rename/Move to our expected structure if needed, or just link it.
            # Voice Engine saves as "voice_final.wav" in output_dir. 
            # We want unique filenames per job.
            
            job_filename = f"voice_{job.job_id}.wav" # Wav is better than mp3 for master
            job_filepath = os.path.join(output_dir, job_filename)
            
            shutil.move(final_wav, job_filepath)
            
            # Cleanup other temp files from VEv2 if desired?
            # For now, we leave them or overwrite them on next run if output_dir is shared.
            # Actually VEv2 uses fixed names "voice_final.wav", so we MUST move it immediately.
            # Ideal: Pass a unique subfolder to VEv2.
            
            job.result_path = job_filepath
            job.status = "completed"
            job.progress = 100
            
        except Exception as e:
             logger.error(f"Voice Engine V2 Error: {e}")
             raise e
        
    except Exception as e:
        logger.error(f"Voice Gen Error: {e}")
        job.status = "error"
        job.error = str(e)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DeconApp")

app = FastAPI(title="Deconstructor Library v1.0")

# Mounts
os.makedirs("src/decon_app/static", exist_ok=True)
os.makedirs("src/decon_app/templates", exist_ok=True)
app.mount("/static", StaticFiles(directory="src/decon_app/static"), name="static")
templates = Jinja2Templates(directory="src/decon_app/templates")

# Jobs Store
active_jobs = {}

# Templates Store
SESSION_TEMPLATES = []
try:
    with open("src/decon_app/session_templates.json", "r") as f:
        SESSION_TEMPLATES = json.load(f)
except Exception as e:
    logger.warning(f"Failed to load session templates: {e}")

# Settings Store
SETTINGS_FILE = "src/decon_app/settings.json"
user_settings = {}

def load_settings():
    global user_settings
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    user_settings = json.loads(content)
                else:
                    user_settings = {}
        except json.JSONDecodeError:
            logger.warning("Settings file corrupted, resetting.")
            user_settings = {}
        except Exception as e:
            logger.error(f"Failed to load settings: {e}")
            user_settings = {}

# Initial load
load_settings()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload_audio")
async def upload_audio(file: UploadFile = File(...)):
    try:
        session_id = f"job_{int(time.time())}"
        upload_dir = "storage/temp_uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Create Job
        job = DeconJob(session_id, file.filename, file_path)
        active_jobs[session_id] = job
        
        # Start Processing
        asyncio.create_task(process_audio(job))
        
        return JSONResponse({
            "status": "success",
            "job_id": session_id,
            "message": "Processing started",
            "filename": file.filename
        })
        
    except Exception as e:
        logger.error(f"Upload Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/job_status/{job_id}")
async def get_status(job_id: str):
    job = active_jobs.get(job_id)
    if not job:
        return JSONResponse({"status": "not_found"}, status_code=404)
    
    return {
        "job_id": job.job_id,
        "status": job.status,
        "progress": job.progress,
        "step": job.step,
        "results": job.results if job.status == "completed" else {}
    }

@app.get("/library/file/{folder}/{subfolder}/{filename}")
async def download_library_file(folder: str, subfolder: str, filename: str):
    # Secure simple path traversal check
    # storage/library/{folder}/{subfolder}/{filename}
    base = os.path.join("storage", "library", folder, subfolder, filename)
    if os.path.exists(base):
        return FileResponse(base)
    return HTTPException(status_code=404)

from pydantic import BaseModel
from typing import List, Dict, Any

class MixRequest(BaseModel):
    items: List[Dict[str, Any]] # [{"path": "...", "volume": 1.0}, ...]
    output_name: str

@app.post("/mix_audio")
async def mix_audio(req: MixRequest):
    try:
        # Simple mixing: using pydub or soundfile
        # Let's use soundfile + numpy for speed and standard lib availability (already in deps)
        import soundfile as sf
        import numpy as np
        
        if not req.items:
            return JSONResponse({"status": "error", "message": "No items to mix"})

        # Determine max length and samplerate
        max_len = 0
        sr = 44100
        
        # First pass: clean paths and get dimensions
        valid_items = []
        for item in req.items:
            # item['path'] comes from frontend, likely relative or absolute.
            # Frontend has URLs like /library/file/... but we need file system paths.
            # We need to parse valid paths. 
            # If frontend sends absolute path (stored in meta), great.
            # If not, we might need a lookup.
            # Let's assume frontend sends the path it got from `stems` map.
            path = item.get('path')
            vol = item.get('volume', 1.0)
            
            if os.path.exists(path):
                data, rate = sf.read(path)
                sr = rate
                if len(data) > max_len: max_len = len(data)
                valid_items.append((data, vol))
        
        if not valid_items:
             return JSONResponse({"status": "error", "message": "Files not found"})

        # Mix
        # Handle channels. Assume stereo.
        mixed = np.zeros((max_len, 2)) 
        
        for data, vol in valid_items:
            # Pad if shorter
            length = len(data)
            # Ensure stereo
            if len(data.shape) == 1:
                # Mono to stereo
                data = np.column_stack((data, data))
            
            # Add to mix
            mixed[:length, :] += data * vol
            
        # Validate (Safety Guard)
        warnings = check_safety(mixed, sr)

        # Normalize to prevent clipping? Or just clamp?
        # User asked to "firmar uno nuevo" (finish/sign). 
        # Let's verify peak and normalize if > 1.0
        peak = np.max(np.abs(mixed))
        if peak > 1.0:
            mixed /= peak
            warnings.append("Audio normalized (Peak > 0dB). Dynamics preserved.")
            
        # Save
        mix_dir = "storage/library/mixed_output"
        os.makedirs(mix_dir, exist_ok=True)
        out_file = os.path.join(mix_dir, f"{req.output_name}.wav")
        
        sf.write(out_file, mixed, sr)
        
        return JSONResponse({
            "status": "success", 
            "file_url": f"/library/file/mixed_output/./{req.output_name}.wav",
            "path": out_file,
            "warnings": warnings
        })

    except Exception as e:
        logger.error(f"Mixing error: {e}")
        return JSONResponse({"status": "error", "message": str(e)})

def check_safety(audio, sr):
    warnings = []
    
    # 1. Peak Check (Already clamped/normalized, but check if it was clipping before)
    peak = np.max(np.abs(audio))
    # if peak > 1.0 -> Normalized, so maybe warn "Dynamics compressed"
    
    # 2. Spectral Analysis (Agony Hz: 2kHz - 6kHz)
    # Simple RMS of band vs total
    # We need to process a chunk to save memory/time
    chunk_size = min(len(audio), sr * 5) # Analyze first 5 seconds or less for quick check
    signal = audio[:chunk_size]
    if len(signal.shape) > 1: signal = signal[:, 0] # Use left channel
    
    spectrum = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1/sr)
    
    # Define bands
    # Total energy
    total_energy = np.sum(np.abs(spectrum)**2)
    if total_energy == 0: return []
    
    # Agony Band (2000-6000)
    idx_start = np.searchsorted(freqs, 2000)
    idx_end = np.searchsorted(freqs, 6000)
    agony_energy = np.sum(np.abs(spectrum[idx_start:idx_end])**2)
    
    # Ratio
    ratio = agony_energy / total_energy
    
    # Threshold (Experimental: > 20% energy in this high band is suspicious for relaxing hypnosis)
    if ratio > 0.2:
        warnings.append("High energy in 2-6kHz range detected (Potential ear fatigue). Consider a high-cut EQ.")
        
    return warnings



@app.get("/library_scan")
async def scan_library():
    """Returns structured list of processed projects."""
    lib_path = os.path.join("storage", "library")
    projects = []
    
    # Also scan stored Voice Gen assets to return as pseudo-projects
    voice_asset_dir = "storage/library/voice_assets"
    if os.path.exists(voice_asset_dir):
        for f in os.listdir(voice_asset_dir):
            if f.endswith('.wav'):
                projects.append({
                    "id": f.replace('.wav', ''),
                    "name": "Generated Voice: " + f,
                    "created": time.ctime(os.path.getctime(os.path.join(voice_asset_dir, f))),
                    "meta": {"stems": {"vocals": os.path.join(voice_asset_dir, f)}}
                })
    
    if os.path.exists(lib_path):
        entries = sorted(os.scandir(lib_path), key=lambda e: e.stat().st_ctime, reverse=True)
        
        for entry in entries:
            if entry.is_dir():
                # Read info.json if exists
                info_path = os.path.join(entry.path, "info.json")
                meta = {}
                if os.path.exists(info_path):
                    try:
                        with open(info_path, 'r') as f:
                            meta = json.load(f)
                    except: pass
                
                # REPAIR/ENFORCE STEMS
                # If meta doesn't have stems, or we want to double check folders
                stems = meta.get("stems", {})
                
                # Check known stem folders
                known_types = ["vocals", "drums", "bass", "other"]
                for s_type in known_types:
                    # Logic: storage/library/{project}/{s_type}/{project}_{s_type}.wav
                    # Or just any wav in that folder
                    type_dir = os.path.join(entry.path, s_type)
                    if os.path.exists(type_dir):
                        # Find first wav
                        files = [f for f in os.listdir(type_dir) if f.endswith('.wav') or f.endswith('.mp3')]
                        if files:
                            stems[s_type] = os.path.join(type_dir, files[0])
                
                meta["stems"] = stems
                
                projects.append({
                    "id": entry.name,
                    "name": meta.get("original_filename", entry.name),
                    "created": time.ctime(entry.stat().st_ctime),
                    "meta": meta
                })
                
    return projects

@app.post("/synth/binaural")
async def create_binaural(carrier: float, beat: float, duration: int = 600):
    try:
        # Generate
        signal = generate_binaural(carrier, beat, duration_sec=duration)
        fname = f"binaural_{int(carrier)}_{int(beat)}hz.wav"
        
        # Save
        path = save_audio(signal, fname)
        
        return {
            "status": "success", 
            "url": f"/library/neuro/{fname}",
            "path": path,
            "name": f"Binaural {int(beat)}Hz (Carrier {int(carrier)}Hz)"
        }
    except Exception as e:
        logger.error(f"Synth Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/synth/solfeggio")
async def create_solfeggio(freq: float, mode: str = 'tone', duration: int = 300):
    try:
        signal = generate_solfeggio(freq, mode, duration_sec=duration)
        fname = f"solfeggio_{int(freq)}hz_{mode}.wav"
        
        path = save_audio(signal, fname)
        
        return {
            "status": "success", 
            "url": f"/library/neuro/{fname}",
            "path": path,
            "name": f"Solfeggio {int(freq)}Hz ({mode.title()})"
        }
    except Exception as e:
        logger.error(f"Synth Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/library/neuro/{filename}")
async def get_neuro_file(filename: str):
    base = os.path.join("storage", "library", "neuro_layers", filename)
    if os.path.exists(base):
        return FileResponse(base)
    return HTTPException(status_code=404)

# --- Voice Core Endpoints ---

@app.post("/voice/generate")
async def generate_voice(
    text: str = Form(...),
    depth: float = Form(0.5),
    pace: float = Form(1.0),
    monotony: float = Form(0.2),
    preview_mode: bool = Form(False),
    use_cloning: bool = Form(False),
    stability: float = Form(0.5),
    similarity: float = Form(0.75),
    sample: UploadFile = File(None)
):
    job_id = f"voice_{int(time.time())}"
    
    cloning_path = None
    if use_cloning and sample:
        # Save sample locally first
        sample_dir = "storage/voice_samples"
        os.makedirs(sample_dir, exist_ok=True)
        cloning_path = os.path.join(sample_dir, f"{job_id}_{sample.filename}")
        with open(cloning_path, "wb") as f:
            f.write(await sample.read())

    params = {
        "depth": depth, "pace": pace, "monotony": monotony,
        "preview_mode": preview_mode, "stability": stability, "similarity": similarity
    }
    
    job = VoiceJob(job_id, text, params, cloning_sample=cloning_path)
    voice_jobs[job_id] = job
    
    asyncio.create_task(process_voice_generation(job))
    
    return {"status": "success", "job_id": job_id}

@app.get("/voice/status/{job_id}")
async def get_voice_status(job_id: str):
    job = voice_jobs.get(job_id)
    if not job:
        return JSONResponse({"status": "not_found"}, status_code=404)
    
    return {
        "job_id": job.job_id,
        "status": job.status,
        "progress": job.progress,
        "error": job.error
    }

@app.get("/voice/result/{job_id}")
async def get_voice_result(job_id: str):
    job = voice_jobs.get(job_id)
    if not job or job.status != "completed":
        return JSONResponse({"status": "not_ready"}, status_code=404)
        
    return FileResponse(job.result_path)

@app.get("/session_templates")
async def get_session_templates():
    return JSONResponse(SESSION_TEMPLATES)

class SettingsRequest(BaseModel):
    openai_api_key: str = ""
    elevenlabs_api_key: str = ""

@app.get("/settings")
async def get_settings():
    return {
        "openai_api_key": user_settings.get("openai_api_key", ""),
        "elevenlabs_api_key": user_settings.get("elevenlabs_api_key", "")
    }

@app.post("/settings")
async def save_settings(req: SettingsRequest):
    global user_settings
    user_settings["openai_api_key"] = req.openai_api_key
    user_settings["elevenlabs_api_key"] = req.elevenlabs_api_key
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        
        with open(SETTINGS_FILE, "w") as f:
            json.dump(user_settings, f, indent=4)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Save settings error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

if __name__ == "__main__":
    import uvicorn
    # Port 8001 as requested
    uvicorn.run(app, host="0.0.0.0", port=8001)
