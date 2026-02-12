"""
REALITY ENGINE v2.0 - UNIFIED BACKEND
FastAPI application serving the Glassmorphism Dashboard and unifying 
Sound Gen (TranceEngine) + Analysis (RealityAnalyzer).
Port: 8888
"""

import os
import sys
import shutil
import time
import logging
import asyncio
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Add project root
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec, ScriptContext
from src.analysis.core import analyze_session
from src.analysis.pdf_gen import convert_report_to_pdf

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RealityEnginev2")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🌌 Reality Engine v2.0 Initializing...")
    os.makedirs("storage", exist_ok=True)
    os.makedirs("analysis_output", exist_ok=True)
    yield
    # Shutdown
    logger.info("🌌 Reality Engine v2.0 Shutting down...")

app = FastAPI(title="Reality Engine v2.0", lifespan=lifespan)

# Mount Static & Templates
app.mount("/static", StaticFiles(directory="src/web/static"), name="static")
templates = Jinja2Templates(directory="src/web/templates")

# --- ENDPOINTS ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

from src.engines.voice_lab import VoiceLab
from src.sonic.trance_presets import get_trance_profile # Direct preset access

@app.post("/generate")
async def generate_v4(
    script: str = Form(...),
    voice_id: str = Form("TxGEqnHWrfWFTfGW9XjX"),
    stability: float = Form(50),
    similarity: float = Form(80),
    style: float = Form(0),
    freq: str = Form("963"),
    texture: str = Form("crystal"),
    duration: int = Form(1800),
    sidechain: str = Form("true"), # checkbox check
    pitch_shift: str = Form("false"),
    name: str = Form("User"),
    voice_track_file: str = Form(None), # Modular Input
    sonic_track_file: str = Form(None), # Modular Input
):
    """
    Reality Engine v4.0 - Modular Generation Pipeline
    """
    try:
        session_id = f"v4_{name}_{int(time.time())}"
        output_filename = f"{session_id}.wav"
        output_path = os.path.join("storage", output_filename)
        
        # --- MODULE A: VOICE LAB ---
        voice_audio = None
        
        # If external file provided, use it
        if voice_track_file and voice_track_file.strip():
            logger.info(f"🎤 Using External Voice File: {voice_track_file}")
            # Load it here to pass as array to renderer
            import librosa
            # Assume path relative to storage or CWD. Front end sends 'storage/filename.wav'
            file_path = voice_track_file
            if not os.path.exists(file_path):
                 # Try adding storage/ if missing
                if os.path.exists(os.path.join("storage", file_path)):
                    file_path = os.path.join("storage", file_path)
            
            if os.path.exists(file_path):
                 y, _ = librosa.load(file_path, sr=48000, mono=False)
                 # Handle channels for renderer expected shape (samples, channels) usually?
                 # Renderer expects (samples, 2) or (samples,)
                 if y.ndim == 2: y = y.T # Librosa loads (2, N), we want (N, 2)
                 voice_audio = y
            else:
                 logger.error(f"Voice file not found: {voice_track_file}")
                 # Fallback to generation? Or Error? Let's fallback to generation with warning logic or just fail?
                 # Fail is better for explicit intent. But user might leave it empty for generation.
        
        # If no external file, Generate (unless script is empty?)
        if voice_audio is None:
            if script and len(script.strip()) > 0:
                logger.info("🟢 Module A: Voice Lab Engage (Generating)")
                voice_lab = VoiceLab(sample_rate=48000)
                voice_audio = voice_lab.process_voice(
                    text=script,
                    voice_id=voice_id,
                    stability=stability,
                    similarity=similarity,
                    style=style
                )
            else:
                logger.info("ℹ️ Skip Voice (No Script, No File)")
                # Pass silence or None? RenderMix handles None by skipping voice processing? 
                # If None, it calls generate_voice internally if use_cloud_voice is False.
                # If None and use_cloud_voice is True, it generates cloud voice.
                # We need to explicitly signal "NO VOICE".
                # Hack: Pass 1 sec silence and sidechain will be minimal.
                voice_audio = None # RenderMix default behavior is to Generate if None.
                # We need to tell RenderMix to NOT generate.
                # Currently RenderMix logic is: if external is None -> Generate.
                # We can't change RenderMix easily without breaking logic.
                # So we pass a dummy silence array.
                import numpy as np
                voice_audio = np.zeros((48000, 2), dtype=np.float32)
        
        # --- MODULE B: SONIC LAB CONFIG ---
        logger.info("🟢 Module B: Sonic Lab Configure")
        
        tracks_list = []
        
        # If external sonic file provided
        if sonic_track_file and sonic_track_file.strip():
             logger.info(f"🎹 Using External Sonic File: {sonic_track_file}")
             # Construct File TrackSpec
             # Path safety?
             fpath = sonic_track_file
             if not fpath.startswith("file:"):
                 fpath = f"file:{fpath}"
                 
             sonic_track = TrackSpec(
                type="music",
                source_type="file",
                source_ref=fpath,
                gain_db=-3.0,
                duck_group=1,
                start_ms=0,
                pan=0.0,
                loop=True
             )
             tracks_list.append(sonic_track)
        else:
            # Generate Trance
            preset_map = {
                "963": "STATE_VISION",
                "888": "STATE_MARKET_MODE",
                "639": "STATE_CONNECTION",
                "528": "STATE_DISSOLUTION",
                "432": "STATE_DISSOLUTION"
            }
            preset_key = preset_map.get(str(freq), "STATE_VISION")
            
            trance_track = TrackSpec(
                type="binaural",
                source_type="generator",
                source_ref=f"gen:trance:{preset_key}",
                gain_db=-3.0,
                duck_group=1,
                start_ms=0,
                pan=0.0,
                loop=True
            )
            tracks_list.append(trance_track)
        
        # --- MODULE C: MASTER MIX ---
        logger.info("🟢 Module C: Master Mix")
        renderer = AudioRenderer(sample_rate=48000)
        
        # We need to construct a lightweight plan
        plan = MixPlan(tracks=tracks_list)
        ctx = ScriptContext(user_name=name, preferred_place="Sanctuary")
        
        # Render Call - Passing pre-generated voice
        # We need to update render_mix to accept 'override_voice_array'
        use_sidechain = (sidechain == "true")
        do_pitch_shift = (pitch_shift == "true")
        
        renderer.render_mix(
            mix_plan=plan,
            script_text=script,
            output_path=output_path,
            context=ctx,
            duration_sec=float(duration),
            external_voice_audio=voice_audio, # v4.0 Injection
            mastering_options={
                "sidechain": use_sidechain, 
                "pitch_shift": do_pitch_shift
            }
        )
        
        # Return Metrics immediately (mocked for now, or real if available)
        return JSONResponse({
            "status": "success",
            "file_url": f"/download/{output_filename}",
            "metrics": {
                "phi_ratio": "0.618",
                "state": "FLOW",
                "purity_963": (freq == "963"),
                "peaks": [f"{freq} Hz", f"{float(freq)/2} Hz"]
            }
        })

    except Exception as e:
        logger.error(f"v4 Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/generate_voice_only")
async def generate_voice_only(
    script: str = Form(...),
    voice_id: str = Form("TxGEqnHWrfWFTfGW9XjX"),
    stability: float = Form(50),
    similarity: float = Form(80),
    style: float = Form(0),
    name: str = Form("User")
):
    try:
        session_id = f"voice_only_{int(time.time())}"
        output_filename = f"{session_id}.wav"
        output_path = os.path.join("storage", output_filename)
        
        logger.info("🎤 Generate Voice Only...")
        voice_lab = VoiceLab(sample_rate=48000)
        voice_audio = voice_lab.process_voice(script, voice_id, stability, similarity, style)
        
        # Pass through Renderer for final polish (EQ, Reverb etc)?
        # Or just save raw? User might want raw for modularity.
        # But plan said "Voz Limpia + Efectos".
        # Let's use RenderMix with empty plan so it applies Voice DSP (EQ, Reverb, Pitch Shift default?)
        
        renderer = AudioRenderer(sample_rate=48000)
        # Empty plan -> no music
        plan = MixPlan(tracks=[])
        
        renderer.render_mix(
            mix_plan=plan,
            script_text=script,
            output_path=output_path,
            context=None,
            duration_sec=len(voice_audio)/48000 + 1.0, # Exact duration
            external_voice_audio=voice_audio,
            mastering_options={"sidechain": False, "pitch_shift": False} # No sidechain needed if no music
        )
        
        return JSONResponse({
            "status": "success",
            "file_url": f"/download/{output_filename}",
            "file_path": output_filename # For UI to auto-fill
        })
    except Exception as e:
        logger.error(f"Voice Only Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/generate_sonic_only")
async def generate_sonic_only(
    freq: str = Form("963"),
    texture: str = Form("crystal"),
    duration: int = Form(1800),
    name: str = Form("User")
):
    try:
        session_id = f"sonic_only_{int(time.time())}"
        output_filename = f"{session_id}.wav"
        output_path = os.path.join("storage", output_filename)
        
        logger.info(f"🌀 Generate Sonic Only: {freq}Hz")
        
        preset_map = {
            "963": "STATE_VISION",
            "888": "STATE_MARKET_MODE",
            "639": "STATE_CONNECTION",
            "528": "STATE_DISSOLUTION",
            "432": "STATE_DISSOLUTION"
        }
        preset_key = preset_map.get(str(freq), "STATE_VISION")
        
        trance_track = TrackSpec(
            type="binaural",
            source_type="generator",
            source_ref=f"gen:trance:{preset_key}",
            gain_db=-3.0,
            duck_group=1, # Doesn't matter if no voice
            start_ms=0,
            pan=0.0,
            loop=True
        )
        
        renderer = AudioRenderer(sample_rate=48000)
        plan = MixPlan(tracks=[trance_track])
        
        # Use dummy silence for voice so render_mix doesn't generate one
        import numpy as np
        dummy_voice = np.zeros((48000, 2), dtype=np.float32)
        
        renderer.render_mix(
            mix_plan=plan,
            script_text="",
            output_path=output_path,
            context=None,
            duration_sec=float(duration),
            external_voice_audio=dummy_voice,
            mastering_options={"sidechain": False, "pitch_shift": False} 
        )
        
        return JSONResponse({
            "status": "success",
            "file_url": f"/download/{output_filename}",
            "file_path": output_filename # For UI to auto-fill
        })
    except Exception as e:
        logger.error(f"Sonic Only Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/analyze")
async def analyze_upload(file: UploadFile = File(...)):
    """
    Analyzes an uploaded file.
    """
    try:
        temp_path = f"storage/upload_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        session_id = f"upload_{int(time.time())}"
        analysis_dir = f"analysis_output/{session_id}"
        os.makedirs(analysis_dir, exist_ok=True)
        
        # Run Analysis
        metrics = analyze_session(temp_path, output_dir=analysis_dir)
        
        # Generate PDF
        try:
            with open(f"{analysis_dir}/report.md", "r") as f:
                report_md = f.read()
            convert_report_to_pdf(report_md, analysis_dir)
            pdf_available = True
        except Exception as e:
            logger.error(f"PDF Gen Error: {e}")
            pdf_available = False
        
        return JSONResponse({
            "status": "success", 
            "analysis_id": session_id,
            "metrics": metrics,
            "file_url": f"/download/upload_{file.filename}",
            "pdf_url": f"/download_report/{session_id}" if pdf_available else None,
            "duration": 0
        })
        
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/report/{analysis_id}")
async def get_report(analysis_id: str):
    """
    Returns the report HTML + Metrics.
    """
    report_path = f"analysis_output/{analysis_id}/report.md"
    if os.path.exists(report_path):
        with open(report_path, "r") as f:
            md = f.read()
        return {"markdown": md}
    return JSONResponse({"message": "Not found"}, status_code=404)

@app.get("/download/{filename}")
async def download_file(filename: str):
    path = os.path.join("storage", filename)
    if os.path.exists(path):
        return FileResponse(path, filename=filename)
    return HTTPException(status_code=404)

@app.get("/download_report/{analysis_id}")
async def download_report(analysis_id: str):
    path = f"analysis_output/{analysis_id}/report.pdf"
    if os.path.exists(path):
        return FileResponse(path, filename=f"Report_{analysis_id}.pdf")
    return HTTPException(status_code=404)

@app.get("/download_report/{analysis_id}")
async def download_report(analysis_id: str):
    path = f"analysis_output/{analysis_id}/report.pdf"
    if os.path.exists(path):
        return FileResponse(path, filename=f"Report_{analysis_id}.pdf")
    return HTTPException(status_code=404)

# --- LIBRARY ENDPOINTS ---
@app.get("/files")
async def list_files():
    """List all WAV files in storage."""
    files = []
    if os.path.exists("storage"):
        # Sort by creation time desc
        paths = [
            os.path.join("storage", f) 
            for f in os.listdir("storage") 
            if f.endswith(".wav")
        ]
        paths.sort(key=os.path.getctime, reverse=True)
        
        for p in paths:
            fname = os.path.basename(p)
            size = os.path.getsize(p) / (1024*1024)
            files.append({
                "filename": fname,
                "size_mb": round(size, 2),
                "created": time.ctime(os.path.getctime(p))
            })
    return files

@app.post("/analyze_existing")
async def analyze_existing(filename: str = Form(...)):
    """Analyze a file already in storage."""
    file_path = os.path.join("storage", filename)
    if not os.path.exists(file_path):
        return JSONResponse({"status": "error", "message": "File not found"}, status_code=404)
        
    try:
        session_id = f"analysis_{int(time.time())}"
        analysis_dir = f"analysis_output/{session_id}"
        os.makedirs(analysis_dir, exist_ok=True)
        
        metrics = analyze_session(file_path, output_dir=analysis_dir)
        
        # Generate PDF
        try:
            with open(f"{analysis_dir}/report.md", "r") as f:
                report_md = f.read()
            convert_report_to_pdf(report_md, analysis_dir)
            pdf_available = True
        except Exception as e:
            logger.error(f"PDF Gen Error: {e}")
            pdf_available = False
            
        return JSONResponse({
            "status": "success",
            "analysis_id": session_id,
            "metrics": metrics,
            "file_url": f"/download/{filename}",
            "pdf_url": f"/download_report/{session_id}" if pdf_available else None
        })
    except Exception as e:
        logger.error(f"Analysis Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

# --- DECONSTRUCTOR (LAB) ENDPOINTS ---
from src.analysis.deconstructor import DeconstructorJob, decompose_track

active_jobs = {}

@app.post("/decompose")
async def start_decomposition(
    file: UploadFile = File(...),
    mode: str = Form("quick") # quick or quality
):
    """
    Start a background decomposition job.
    """
    try:
        session_id = f"decon_{int(time.time())}"
        job_dir = f"storage/deconstructed/{session_id}"
        os.makedirs(job_dir, exist_ok=True)
        
        # Save uploaded file
        input_path = os.path.join(job_dir, "original.wav") # Force wav extension for simplicity or keep original
        # If original has no extension, soundfile might complain, so let's keep extension from filename
        ext = os.path.splitext(file.filename)[1]
        if not ext: ext = ".wav"
        input_path = os.path.join(job_dir, f"original{ext}")
        
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Create Job
        job = DeconstructorJob(session_id, input_path, mode)
        active_jobs[session_id] = job
        
        # Start Background Task
        asyncio.create_task(decompose_track(job))
        
        return JSONResponse({
            "status": "success",
            "job_id": session_id,
            "message": "Deconstruction started"
        })
        
    except Exception as e:
        logger.error(f"Decompose Start Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.get("/decompose/{job_id}")
async def get_job_status(job_id: str):
    job = active_jobs.get(job_id)
    if not job:
        return JSONResponse({"status": "error", "message": "Job not found"}, status_code=404)
    
    return {
        "job_id": job.job_id,
        "status": job.status,
        "progress": job.progress,
        "step_desc": job.step_desc
    }

@app.get("/decompose/{job_id}/result")
async def get_job_result(job_id: str):
    job = active_jobs.get(job_id)
    if not job:
        return JSONResponse({"status": "error", "message": "Job not found"}, status_code=404)
        
    if job.status != "completed":
        return JSONResponse({"status": "pending", "message": "Job not ready"}, status_code=202)
        
    # Construct URLs
    results = job.results.copy()
    # Ensure paths are served correctly via /download/ endpoint logic?
    # Currently /download/{filename} serves from storage/.
    # Deconstructed files are in storage/deconstructed/{job_id}/...
    # We need to serve them. 
    # Let's add a generic file server or update download endpoint.
    # For now, let's update /download endpoint to handle subdirs if needed, OR just expose the deconstructed dir.
    
    # Actually, simpler: /download/deconstructed/{job_id}/{filename}
    
    return {
        "status": "success",
        "results": {
            "vocals_url": f"/download_decon/{job_id}/vocals.wav",
            "music_url": f"/download_decon/{job_id}/music.wav",
            "transcription": results.get('transcription', ""),
            "segments": results.get('segments', []),
            "analysis": results.get('analysis', {})
        }
    }

@app.get("/download_decon/{job_id}/{filename}")
async def download_decon_file(job_id: str, filename: str):
    path = f"storage/deconstructed/{job_id}/{filename}"
    if os.path.exists(path):
        return FileResponse(path, filename=filename)
    return HTTPException(status_code=404)

@app.get("/deconstructions")
async def get_deconstruction_history():
    """Returns the list of past deconstruction jobs."""
    history_path = "storage/decon_history.json"
    if not os.path.exists(history_path):
        return []
        
    try:
        with open(history_path, "r") as f:
            history = json.load(f)
        return history
    except Exception as e:
        logger.error(f"Error reading history: {e}")
        return []

# --- PREVIEW ENDPOINTS ---
@app.post("/preview_voice")
async def preview_voice(
    script: str = Form("Probando síntesis de voz."),
    voice_id: str = Form(...),
    stability: float = Form(50),
    similarity: float = Form(80),
    style: float = Form(0)
):
    try:
        # Generate short snippet (max 100 chars)
        short_script = script[:150] if len(script) > 150 else script
        session_id = f"preview_voice_{int(time.time())}"
        output_filename = f"{session_id}.wav"
        output_path = os.path.join("storage", output_filename)
        
        logger.info(f"🎤 Preview Voice: {voice_id}")
        voice_lab = VoiceLab(sample_rate=48000)
        audio_data = voice_lab.process_voice(short_script, voice_id, stability, similarity, style)
        
        # Save to disk
        import soundfile as sf
        sf.write(output_path, audio_data, 48000)
        
        return JSONResponse({
            "status": "success",
            "file_url": f"/download/{output_filename}"
        })
    except Exception as e:
        logger.error(f"Preview Voice Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@app.post("/preview_sonic")
async def preview_sonic(
    freq: str = Form("963"),
    texture: str = Form("crystal")
):
    try:
        session_id = f"preview_sonic_{int(time.time())}"
        output_filename = f"{session_id}.wav"
        output_path = os.path.join("storage", output_filename)
        
        logger.info(f"🌀 Preview Sonic: {freq}Hz {texture}")
        
        preset_map = {
            "963": "STATE_VISION",
            "888": "STATE_MARKET_MODE",
            "639": "STATE_CONNECTION",
            "528": "STATE_DISSOLUTION",
            "432": "STATE_DISSOLUTION"
        }
        preset_key = preset_map.get(str(freq), "STATE_VISION")
        
        trance_track = TrackSpec(
            type="binaural",
            source_type="generator",
            source_ref=f"gen:trance:{preset_key}",
            gain_db=-3.0,
            duck_group=1,
            start_ms=0,
            pan=0.0,
            loop=True
        )
        
        renderer = AudioRenderer(sample_rate=48000)
        plan = MixPlan(tracks=[trance_track])
        
        # Render 15 seconds
        renderer.render_mix(
            mix_plan=plan,
            script_text="",
            output_path=output_path,
            context=None,
            duration_sec=15.0,
            external_voice_audio=None,
            mastering_options={"sidechain": False, "pitch_shift": False}
        )
        
        return JSONResponse({
            "status": "success",
            "file_url": f"/download/{output_filename}"
        })
    except Exception as e:
        logger.error(f"Preview Sonic Error: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8888)
