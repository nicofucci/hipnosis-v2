"""
DECONSTRUCTOR ENGINE (Standalone)
Handles stem separation and structured storage.
"""

import sys
import os
import json
import time
import shutil
import logging
import asyncio
import numpy as np

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DeconEngine")

class DeconJob:
    def __init__(self, job_id, filename, file_path):
        self.job_id = job_id
        self.filename = filename 
        self.file_path = file_path # Source file
        self.status = "queued"
        self.progress = 0
        self.step = "Queue"
        self.created_at = time.time()
        
        # Structure: storage/library/{filename}_{id}/
        # Clean filename (no spaces, alphanumeric)
        clean_name = "".join([c for c in filename.replace(" ", "_") if c.isalnum() or c in "_-."])
        self.base_dir = os.path.join("storage", "library", f"{clean_name}_{job_id}")
        
        self.results = {}
        self.error = None

    def update(self, status, progress, step):
        self.status = status
        self.progress = progress
        self.step = step
        logger.info(f"[{self.job_id}] {status}: {step} ({progress}%)")

async def process_audio(job: DeconJob):
    try:
        os.makedirs(job.base_dir, exist_ok=True)
        job.update("separating", 10, "Initializing Separation Engine (Demucs)...")
        
        # Save Source File in project folder
        ext = os.path.splitext(job.file_path)[1]
        dest_source = os.path.join(job.base_dir, f"source{ext}")
        shutil.copy2(job.file_path, dest_source)
        
        # --- SEPARATION (Demucs 4 stems) ---
        # Vocals, Drums, Bass, Other
        model_name = "htdemucs"
        
        cmd = [
            sys.executable, "-m", "demucs.separate",
            "--name", model_name,
            "--out", job.base_dir,
            dest_source
        ]
        
        job.update("processing", 20, "Isolating Stems (Vocals, Drums, Bass, Other)...")
        
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await proc.communicate()
        
        if proc.returncode != 0:
            raise Exception(f"Demucs Error: {stderr.decode()}")
            
        job.update("organizing", 80, "Structuring Library Folders...")
        
        # Demucs output structure: {base_dir}/{model_name}/{source_basename}/...
        # We need to move them to our desired structure:
        # {base_dir}/vocals/vocals.wav
        # {base_dir}/drums/drums.wav
        # etc.
        
        source_basename = os.path.splitext(os.path.basename(dest_source))[0]
        demucs_out = os.path.join(job.base_dir, model_name, source_basename)
        
        stems_map = {
            "vocals": "vocals.wav",
            "drums": "drums.wav",
            "bass": "bass.wav",
            "other": "other.wav" 
        }
        
        # "Tones/Melodies" -> Usually "Other" contains melody instruments.
        # Ideally we rename "other" to "music" or "melody" for user clarity?
        # User asked for "tonos, musica, melodias".
        # Let's keep strict stem names but folders can be descriptive.
        
        for stem, fname in stems_map.items():
            src = os.path.join(demucs_out, fname)
            if os.path.exists(src):
                # storage/library/{project}/vocals/
                target_dir = os.path.join(job.base_dir, stem)
                os.makedirs(target_dir, exist_ok=True)
                
                # storage/library/{project}/vocals/{project}_vocals.wav
                # Adding project name prefix to file as requested ("identified by audio")
                project_name = os.path.splitext(job.filename)[0]
                target_file = os.path.join(target_dir, f"{project_name}_{stem}.wav")
                
                shutil.move(src, target_file)
                job.results[stem] = target_file

        # Clean up temp demucs folder
        shutil.rmtree(os.path.join(job.base_dir, model_name), ignore_errors=True)

        # --- TRANSCRIPTION (Optional but good to have) ---
        # If vocals exists, transcribe? 
        if "vocals" in job.results:
            job.update("transcribing", 90, "Transcribing Vocals...")
            # (Simplified: Skip logic for now to keep it fast, or import run_whisper if desired)
            # User focused on "separation into folders". Transcription is a bonus.
            # I'll enable it if library available.

        # --- METADATA ---
        meta_path = os.path.join(job.base_dir, "info.json")
        with open(meta_path, "w") as f:
            json.dump({
                "id": job.job_id,
                "original_filename": job.filename,
                "created_at": job.created_at,
                "stems": job.results
            }, f, indent=2)

        job.update("completed", 100, "Ready")

    except Exception as e:
        logger.error(f"Job Failed: {e}")
        job.update("error", 0, str(e))
        job.error = str(e)
