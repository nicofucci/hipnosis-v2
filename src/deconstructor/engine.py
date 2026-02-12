"""
DECONSTRUCTOR — GOLD ARCHITECTURE: Engine
Main async worker that orchestrates separation, transcription, and analysis.
Manages job state, folder structure, manifest, and error handling.
"""

import sys
import os
import json
import time
import shutil
import logging
import asyncio
import traceback
from datetime import datetime
from typing import Dict, Optional

import numpy as np
import librosa
import soundfile as sf

from .models import (
    DeconstructorJob, JobStatus, JobMode,
    Manifest, ModelsUsed, AudioInfo, HardwareInfo, Timings,
    StemPaths, TranscriptionResult, TranscriptionSegment,
)
from .analyzer import analyze_stems

logger = logging.getLogger("Deconstructor.Engine")

# ─── IN-MEMORY JOB STORE (upgrade to Redis/SQLite for persistence) ───
_jobs: Dict[str, DeconstructorJob] = {}
_job_data: Dict[str, dict] = {}  # Extra data not in Pydantic model (file paths, etc.)

STORAGE_ROOT = os.path.join("storage", "deconstructor")


def get_job(job_id: str) -> Optional[DeconstructorJob]:
    return _jobs.get(job_id)


def get_all_jobs() -> list:
    return list(_jobs.values())


def create_job(job_id: str, filename: str, file_path: str, mode: str) -> DeconstructorJob:
    """Create a new job and its folder structure."""
    job = DeconstructorJob(
        job_id=job_id,
        mode=JobMode(mode),
        original_filename=filename,
    )
    _jobs[job_id] = job

    # Create Gold Architecture folder structure
    job_dir = os.path.join(STORAGE_ROOT, job_id)
    for subdir in ["input", "stems", "transcription", "analysis", "logs"]:
        os.makedirs(os.path.join(job_dir, subdir), exist_ok=True)

    # Copy input file
    input_dest = os.path.join(job_dir, "input", "original.wav")
    shutil.copy2(file_path, input_dest)

    _job_data[job_id] = {
        "job_dir": job_dir,
        "input_path": input_dest,
        "stems": {},
    }

    logger.info(f"Job {job_id} created → {job_dir}")
    return job


def _update_job(job: DeconstructorJob, status: JobStatus, progress: int, step: str):
    """Update job state atomically."""
    job.status = status
    job.progress = progress
    job.current_step = step
    job.updated_at = datetime.now()
    job.elapsed_time = (datetime.now() - job.created_at).total_seconds()
    logger.info(f"[{job.job_id}] {status.value}: {step} ({progress}%)")


async def process_job(job_id: str):
    """
    Main async worker. Runs separation → transcription → analysis.
    Writes manifest.json on completion or error.
    """
    job = _jobs.get(job_id)
    data = _job_data.get(job_id)
    if not job or not data:
        return

    job_dir = data["job_dir"]
    input_path = data["input_path"]
    log_path = os.path.join(job_dir, "logs", "job.log")

    # Setup file logger for this job
    fh = logging.FileHandler(log_path)
    fh.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
    job_logger = logging.getLogger(f"Deconstructor.Job.{job_id}")
    job_logger.addHandler(fh)
    job_logger.setLevel(logging.DEBUG)

    timings = Timings()
    t_start = time.time()
    manifest = Manifest(job_id=job_id, mode=job.mode.value)

    try:
        # ─── AUDIO INFO ───────────────────────────────────────
        _update_job(job, JobStatus.QUEUED, 5, "Reading audio metadata...")
        y_info, sr_info = sf.read(input_path)
        duration = len(y_info) / sr_info
        channels = y_info.shape[1] if y_info.ndim > 1 else 1

        manifest.audio_info = AudioInfo(
            duration_sec=round(duration, 2),
            sample_rate=sr_info,
            channels=channels,
        )
        job_logger.info(f"Audio: {duration:.1f}s, {sr_info}Hz, {channels}ch")

        # ─── STEP 0: ORIGINAL AUDIO ANALYSIS (pre-separation) ──
        t_orig = time.time()
        _update_job(job, JobStatus.ANALYZING, 8, "Analyzing original audio (pre-separation)...")

        loop = asyncio.get_event_loop()
        original_analysis = await loop.run_in_executor(
            None,
            analyze_stems,
            os.path.join(job_dir, "analysis"),  # output_dir for viz
            input_path,   # vocals_path → we pass original as "vocals" for voice analysis
            input_path,   # music_path → same original for band/solfeggio analysis
            None,         # drums
            None,         # bass
            "original",   # prefix for viz filenames
        )
        data["original_analysis"] = original_analysis
        job_logger.info(f"Original analysis done in {time.time() - t_orig:.1f}s")

        # ─── STEP 1: STEM SEPARATION (Demucs) ─────────────────
        t_sep = time.time()
        _update_job(job, JobStatus.SEPARATING, 10, "Initializing Demucs...")

        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        gpu_name = torch.cuda.get_device_name(0) if device == "cuda" else None
        manifest.hardware = HardwareInfo(device=device, gpu_name=gpu_name)

        model_name = "htdemucs"
        manifest.models.demucs = model_name

        stems_out = os.path.join(job_dir, "stems")

        # Build Demucs command
        cmd = [
            sys.executable, "-m", "demucs.separate",
            "--name", model_name,
            "--out", stems_out,
            input_path,
        ]

        if job.mode == JobMode.QUICK:
            cmd.extend(["--two-stems", "vocals"])

        _update_job(job, JobStatus.SEPARATING, 20, "Separating stems (Demucs)...")
        job_logger.info(f"Running: {' '.join(cmd)}")

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(f"Demucs failed (code {proc.returncode}): {stderr.decode()}")

        job_logger.info(f"Demucs stdout: {stdout.decode()}")
        _update_job(job, JobStatus.SEPARATING, 50, "Organizing stems...")

        # Locate and rename stems
        source_basename = os.path.splitext(os.path.basename(input_path))[0]
        demucs_out = os.path.join(stems_out, model_name, source_basename)

        stem_map = {
            "vocals": "vocals.wav",
            "drums": "drums.wav",
            "bass": "bass.wav",
            "music": "other.wav" if job.mode == JobMode.QUALITY else "no_vocals.wav",
        }

        stem_paths = StemPaths()
        for stem_name, src_filename in stem_map.items():
            src = os.path.join(demucs_out, src_filename)
            if os.path.exists(src):
                dest = os.path.join(stems_out, f"{stem_name}.wav")
                shutil.move(src, dest)
                setattr(stem_paths, stem_name, dest)
                data["stems"][stem_name] = dest
                job_logger.info(f"Stem '{stem_name}' → {dest}")

        # Cleanup Demucs temp folders
        shutil.rmtree(os.path.join(stems_out, model_name), ignore_errors=True)

        timings.separation_sec = round(time.time() - t_sep, 2)
        _update_job(job, JobStatus.SEPARATING, 55, "Separation complete")

        # ─── STEP 2: TRANSCRIPTION (Whisper) ───────────────────
        t_trans = time.time()
        _update_job(job, JobStatus.TRANSCRIBING, 60, "Loading Whisper model...")

        vocals_file = data["stems"].get("vocals")
        transcription = TranscriptionResult()

        if vocals_file and os.path.exists(vocals_file):
            whisper_model = "tiny" if job.mode == JobMode.QUICK else "medium"
            manifest.models.whisper = whisper_model

            _update_job(job, JobStatus.TRANSCRIBING, 65, f"Transcribing ({whisper_model})...")

            loop = asyncio.get_event_loop()
            segments = await loop.run_in_executor(
                None, _run_whisper, vocals_file, whisper_model, device
            )

            transcription.text = " ".join([s.text for s in segments])
            transcription.segments = segments

            # Save transcription files
            trans_dir = os.path.join(job_dir, "transcription")
            with open(os.path.join(trans_dir, "transcription.json"), "w") as f:
                json.dump({"text": transcription.text}, f, indent=2, ensure_ascii=False)
            with open(os.path.join(trans_dir, "segments.json"), "w") as f:
                json.dump([s.model_dump() for s in segments], f, indent=2, ensure_ascii=False)

            job_logger.info(f"Transcription: {len(segments)} segments, {len(transcription.text)} chars")

        timings.transcription_sec = round(time.time() - t_trans, 2)

        # ─── STEP 3: DEEP ANALYSIS ────────────────────────────
        t_anal = time.time()
        _update_job(job, JobStatus.ANALYZING, 90, "Running deep frequency analysis...")

        loop = asyncio.get_event_loop()
        analysis = await loop.run_in_executor(
            None,
            analyze_stems,
            os.path.join(job_dir, "analysis"),
            data["stems"].get("vocals"),
            data["stems"].get("music"),
            data["stems"].get("drums"),
            data["stems"].get("bass"),
        )

        timings.analysis_sec = round(time.time() - t_anal, 2)

        # ─── FINALIZE ─────────────────────────────────────────
        timings.total_sec = round(time.time() - t_start, 2)
        manifest.timings = timings

        # Store result data for the API
        data["result"] = {
            "stems": stem_paths,
            "transcription": transcription,
            "analysis": analysis,
            "original_analysis": data.get("original_analysis", analysis),
        }

        # Write manifest.json
        manifest_path = os.path.join(job_dir, "manifest.json")
        with open(manifest_path, "w") as f:
            f.write(manifest.model_dump_json(indent=2))

        _update_job(job, JobStatus.COMPLETED, 100, "Ready")
        job_logger.info(f"Job completed in {timings.total_sec:.1f}s")

    except Exception as e:
        timings.total_sec = round(time.time() - t_start, 2)
        manifest.timings = timings

        tb = traceback.format_exc()
        job_logger.error(f"Job failed: {e}\n{tb}")
        logger.error(f"Job {job_id} failed: {e}")

        job.status = JobStatus.ERROR
        job.error_message = str(e)
        job.current_step = f"Error: {str(e)}"
        job.updated_at = datetime.now()

        # Write manifest with error status
        manifest_path = os.path.join(job_dir, "manifest.json")
        try:
            manifest_data = json.loads(manifest.model_dump_json())
            manifest_data["status"] = "error"
            manifest_data["error"] = str(e)
            with open(manifest_path, "w") as f:
                json.dump(manifest_data, f, indent=2)
        except Exception:
            pass

    finally:
        job_logger.removeHandler(fh)
        fh.close()


def _run_whisper(audio_path: str, model_size: str, device: str) -> list:
    """Blocking Whisper call (run in executor)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        logger.warning("faster_whisper not installed, skipping transcription")
        return []

    compute_type = "float16" if device == "cuda" else "int8"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments_gen, info = model.transcribe(audio_path, beam_size=5)

    result = []
    for s in segments_gen:
        result.append(TranscriptionSegment(
            start=round(s.start, 3),
            end=round(s.end, 3),
            text=s.text.strip(),
        ))

    # Free GPU memory
    del model
    import torch
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return result
