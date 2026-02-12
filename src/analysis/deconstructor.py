"""
REALITY ENGINE - DECONSTRUCTOR MODULE (v2.6 Lab)
Handles audio stem separation, transcription, and spectral analysis.
"""

import sys
import os
import json
import time
import shutil
import logging
import asyncio
import numpy as np
import librosa
import soundfile as sf
import torch

# Heavy Libs (Lazy load inside functions if preferred, but usually top level is fine if deps are satisfied)
try:
    import demucs.separate
    from faster_whisper import WhisperModel
except ImportError:
    print("⚠️ Deconstructor dependencies missing. Please install requirements-deconstructor.txt")

logger = logging.getLogger("Deconstructor")

class DeconstructorJob:
    def __init__(self, job_id: str, file_path: str, mode: str = "quick"):
        self.job_id = job_id
        self.file_path = file_path
        self.mode = mode
        self.status = "queued" # queued, separating, transcribing, analyzing, completed, error
        self.progress = 0
        self.step_desc = "Waiting in queue..."
        self.created_at = time.time()
        self.output_dir = f"storage/deconstructed/{job_id}"
        self.results = {}
        self.error_msg = None

    def update(self, status, progress, desc):
        self.status = status
        self.progress = progress
        self.step_desc = desc
        logger.info(f"[{self.job_id}] {status}: {desc} ({progress}%)")

async def decompose_track(job: DeconstructorJob):
    """
    Main async worker function.
    """
    try:
        os.makedirs(job.output_dir, exist_ok=True)
        job.update("separating", 10, "Initializing Demucs...")

        # --- STEP 1: STEM SEPARATION (Demucs) ---
        # Command line wrapper is easiest, or use API if available. 
        # Demucs API is a bit complex, subprocess is safer for memory isolation usually,
        # but let's try calling main directly or using a wrapper.
        # Ideally using `demucs.separate.main` via kwargs.
        
        # Demucs models: 'htdemucs' (default, high quality), 'htdemucs_ft' (fine tuned).
        # Quick mode -> 'htdemucs_6s' (maybe?) or just accept it takes time.
        # Actually 'htdemucs' is fast enough on GPU, slow on CPU.
        # We'll use 'htdemucs' model.
        
        model_name = "htdemucs" 
        
        # We need to construct the command arguments for demucs
        # demucs -n htdemucs -o {job.output_dir} {job.file_path} --mp3 (if we want mp3) or --float32 for wav
        
        # NOTE: Running Demucs in-process might block the event loop if not careful.
        # Run in a thread or subprocess.
        job.update("separating", 20, "Separating Stems (Demucs)...")
        
        cmd = [
            sys.executable, "-m", "demucs.separate",
            "--name", model_name,
            "--out", job.output_dir,
            job.file_path
        ]
        
        if job.mode == "quick":
            cmd.extend(["--two-stems", "vocals"]) # Only vocals and 'other' (music)
        
        # Wait for subprocess
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await proc.communicate()
        
        if proc.returncode != 0:
            raise Exception(f"Demucs failed: {stderr.decode()}")
            
        job.update("separating", 50, "Separation Complete")
        
        # Locate files
        # Demucs structure: output_dir / model_name / file_basename / {vocals.wav, other.wav...}
        filename = os.path.splitext(os.path.basename(job.file_path))[0]
        base_out = os.path.join(job.output_dir, model_name, filename)
        
        vocals_path = os.path.join(base_out, "vocals.wav")
        music_path = os.path.join(base_out, "no_vocals.wav") if job.mode == "quick" else os.path.join(base_out, "other.wav")
        # Rename for simplicity
        final_vocals = os.path.join(job.output_dir, "vocals.wav")
        final_music = os.path.join(job.output_dir, "music.wav")
        
        if os.path.exists(vocals_path):
            shutil.move(vocals_path, final_vocals)
        if os.path.exists(music_path):
            shutil.move(music_path, final_music)
            
        # Clean up subfolders
        shutil.rmtree(os.path.join(job.output_dir, model_name), ignore_errors=True)
        
        job.results['vocals_path'] = f"deconstructed/{job.job_id}/vocals.wav"
        job.results['music_path'] = f"deconstructed/{job.job_id}/music.wav"

        # --- STEP 2: TRANSCRIPTION (Whisper) ---
        job.update("transcribing", 60, "Transcribing Vocals (Whisper)...")
        
        # Model selection
        w_model_size = "tiny" if job.mode == "quick" else "small" 
        # "small" is good balance. "medium" is slow on CPU.
        
        # Run in threadexecutor to avoid blocking
        loop = asyncio.get_event_loop()
        segments = await loop.run_in_executor(None, run_whisper, final_vocals, w_model_size)
        
        # Format segments
        transcript_text = " ".join([s['text'] for s in segments])
        
        # Save JSON
        trans_path = os.path.join(job.output_dir, "transcription.json")
        with open(trans_path, "w") as f:
            json.dump({"text": transcript_text, "segments": segments}, f, indent=2)
            
        job.results['transcription'] = transcript_text
        job.results['segments'] = segments

        # --- STEP 3: ANALYSIS (Spectral) ---
        job.update("analyzing", 85, "Analyzing Frequencies...")
        
        analysis_metrics = await loop.run_in_executor(None, run_analysis, final_music, final_vocals)
        
        job.results['analysis'] = analysis_metrics
        
        # Save result JSON
        res_path = os.path.join(job.output_dir, "result.json")
        with open(res_path, "w") as f:
            json.dump(job.results, f, indent=2)

        job.update("completed", 100, "Ready")

        # --- SAVE HISTORY ---
        history_path = "storage/decon_history.json"
        history_entry = {
            "id": job.job_id,
            "filename": os.path.basename(job.file_path),
            "timestamp": job.created_at,
            "mode": job.mode,
            "results": job.results
        }
        
        try:
            history = []
            if os.path.exists(history_path):
                with open(history_path, "r") as f:
                    try:
                        history = json.load(f)
                    except json.JSONDecodeError:
                        history = []
            
            history.insert(0, history_entry) # Newest first
            
            with open(history_path, "w") as f:
                json.dump(history, f, indent=2)
                
        except Exception as h_err:
            logger.error(f"Failed to save history: {h_err}")

    except Exception as e:
        logger.error(f"Job {job.job_id} failed: {e}")
        job.status = "error"
        job.error_msg = str(e)
        job.step_desc = f"Error: {str(e)}"

def run_whisper(audio_path, model_size):
    """Blocking Whisper call"""
    # Run on CPU usually if GPU busy or not available
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, info = model.transcribe(audio_path, beam_size=5)
    
    # Convert generator to list
    result = []
    for s in segments:
        result.append({
            "start": s.start,
            "end": s.end,
            "text": s.text.strip()
        })
    return result

def run_analysis(music_path, vocals_path):
    """Blocking Analysis call"""
    metrics = {}
    
    # Music Analysis
    try:
        y_mus, sr = librosa.load(music_path, sr=None, duration=60) # Analyze first 60s for speed
        
        # RMS / Energy
        rms = np.mean(librosa.feature.rms(y=y_mus))
        metrics['music_rms'] = float(rms)
        
        # Spectral Centroid (Brightness)
        cent = np.mean(librosa.feature.spectral_centroid(y=y_mus, sr=sr))
        metrics['music_brightness'] = float(cent)
        
        # Bands
        spec = np.abs(librosa.stft(y_mus))
        freqs = librosa.fft_frequencies(sr=sr)
        
        # Define bands
        bands = {
            'sub': (20, 60),
            'bass': (60, 250),
            'mids': (250, 4000),
            'highs': (4000, 20000)
        }
        
        band_energy = {}
        for name, (low, high) in bands.items():
            idx = np.where((freqs >= low) & (freqs <= high))[0]
            if len(idx) > 0:
                energy = np.mean(spec[idx, :])
                band_energy[name] = float(energy)
        
        metrics['bands'] = band_energy

    except Exception as e:
        metrics['music_error'] = str(e)

    # Vocals Analysis
    try:
        y_voc, sr = librosa.load(vocals_path, sr=None, duration=60)
        
        # Sibilance (Energy between 5k-8k vs total)
        spec_voc = np.abs(librosa.stft(y_voc))
        freqs_voc = librosa.fft_frequencies(sr=sr)
        
        idx_sib = np.where((freqs_voc >= 5000) & (freqs_voc <= 8000))[0]
        sib_energy = np.mean(spec_voc[idx_sib, :])
        total_energy = np.mean(spec_voc) + 1e-6
        
        metrics['sibilance_ratio'] = float(sib_energy / total_energy)
        
    except Exception as e:
        metrics['vocals_error'] = str(e)
        
    return metrics
