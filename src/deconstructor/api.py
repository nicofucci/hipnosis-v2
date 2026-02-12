"""
DECONSTRUCTOR — GOLD ARCHITECTURE: FastAPI Router
Endpoints for audio decomposition, job tracking, and results.
"""

import os
import uuid
import shutil
import asyncio
import logging
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from .models import (
    DeconstructorJob, JobStatus, DecomposeResponse,
    JobStatusResponse, JobResultResponse,
    StemPaths, TranscriptionResult,
    AnalysisReport, VoiceEngineSuggestions,
)
from .engine import create_job, get_job, get_all_jobs, process_job, _job_data, STORAGE_ROOT

logger = logging.getLogger("Deconstructor.API")

router = APIRouter(prefix="/decompose", tags=["Deconstructor"])


@router.post("", response_model=DecomposeResponse)
async def decompose(
    file: UploadFile = File(...),
    mode: str = Form("quick"),
):
    """
    POST /decompose
    Upload an audio file and start decomposition.
    Mode: 'quick' (2 stems, tiny whisper) or 'quality' (4 stems, medium whisper).
    """
    if mode not in ("quick", "quality"):
        raise HTTPException(400, "mode must be 'quick' or 'quality'")

    # Generate job ID
    job_id = uuid.uuid4().hex[:12]

    # Save upload to temp location
    os.makedirs("temp_uploads", exist_ok=True)
    temp_path = os.path.join("temp_uploads", f"{job_id}_{file.filename}")
    with open(temp_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Create job (sets up folder structure)
    job = create_job(job_id, file.filename, temp_path, mode)

    # Cleanup temp file (already copied to input/)
    try:
        os.remove(temp_path)
    except Exception:
        pass

    # Estimate time
    file_size_mb = len(content) / (1024 * 1024)
    estimated_sec = int(30 + file_size_mb * 2) if mode == "quick" else int(60 + file_size_mb * 5)

    # Launch async worker
    asyncio.create_task(process_job(job_id))

    logger.info(f"Job {job_id} started (mode={mode}, size={file_size_mb:.1f}MB)")

    return DecomposeResponse(
        job_id=job_id,
        status=job.status.value,
        estimated_time_sec=estimated_sec,
    )


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_status(job_id: str):
    """
    GET /decompose/{job_id}
    Returns real-time progress of a job.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")

    return JobStatusResponse(
        job_id=job.job_id,
        status=job.status.value,
        progress=job.progress,
        current_step=job.current_step,
        elapsed_time=round(job.elapsed_time, 1),
    )


@router.get("/{job_id}/result", response_model=JobResultResponse)
async def get_result(job_id: str):
    """
    GET /decompose/{job_id}/result
    Only available when status == 'completed'.
    Returns stems paths, transcription, and analysis summary.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")

    if job.status == JobStatus.ERROR:
        raise HTTPException(500, f"Job failed: {job.error_message}")

    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            409, f"Job not completed yet (status={job.status.value}, progress={job.progress}%)"
        )

    data = _job_data.get(job_id, {})
    result = data.get("result", {})

    stem_analysis = result.get("analysis", AnalysisReport())
    orig_analysis = result.get("original_analysis", AnalysisReport())

    return JobResultResponse(
        stems=result.get("stems", StemPaths()),
        transcription=result.get("transcription", TranscriptionResult()),
        analysis_summary=stem_analysis,
        original_analysis=orig_analysis,
        voice_engine_suggestions=orig_analysis.voice_suggestions,
    )


@router.get("/{job_id}/manifest")
async def get_manifest(job_id: str):
    """GET /decompose/{job_id}/manifest — Returns the manifest.json."""
    manifest_path = os.path.join(STORAGE_ROOT, job_id, "manifest.json")
    if not os.path.exists(manifest_path):
        raise HTTPException(404, "Manifest not found")
    return FileResponse(manifest_path, media_type="application/json")


@router.get("/{job_id}/stem/{stem_name}")
async def download_stem(job_id: str, stem_name: str):
    """GET /decompose/{job_id}/stem/{stem_name} — Download a specific stem WAV."""
    valid_stems = ["vocals", "music", "drums", "bass"]
    if stem_name not in valid_stems:
        raise HTTPException(400, f"Invalid stem. Must be one of: {valid_stems}")

    stem_path = os.path.join(STORAGE_ROOT, job_id, "stems", f"{stem_name}.wav")
    if not os.path.exists(stem_path):
        raise HTTPException(404, f"Stem '{stem_name}' not found for job {job_id}")

    return FileResponse(
        stem_path,
        media_type="audio/wav",
        filename=f"{job_id}_{stem_name}.wav",
    )


@router.get("/{job_id}/analysis/spectrogram")
async def get_spectrogram(job_id: str):
    """GET /decompose/{job_id}/analysis/spectrogram — Stems spectrogram."""
    path = os.path.join(STORAGE_ROOT, job_id, "analysis", "spectrogram.png")
    if not os.path.exists(path):
        raise HTTPException(404, "Spectrogram not generated")
    return FileResponse(path, media_type="image/png")


@router.get("/{job_id}/analysis/waveform")
async def get_waveform(job_id: str):
    """GET /decompose/{job_id}/analysis/waveform — Stems waveform."""
    path = os.path.join(STORAGE_ROOT, job_id, "analysis", "waveform.png")
    if not os.path.exists(path):
        raise HTTPException(404, "Waveform not generated")
    return FileResponse(path, media_type="image/png")


@router.get("/{job_id}/analysis/original_spectrogram")
async def get_original_spectrogram(job_id: str):
    """GET — Original audio spectrogram (pre-separation)."""
    path = os.path.join(STORAGE_ROOT, job_id, "analysis", "original_spectrogram.png")
    if not os.path.exists(path):
        raise HTTPException(404, "Original spectrogram not generated")
    return FileResponse(path, media_type="image/png")


@router.get("/{job_id}/analysis/original_waveform")
async def get_original_waveform(job_id: str):
    """GET — Original audio waveform (pre-separation)."""
    path = os.path.join(STORAGE_ROOT, job_id, "analysis", "original_waveform.png")
    if not os.path.exists(path):
        raise HTTPException(404, "Original waveform not generated")
    return FileResponse(path, media_type="image/png")


@router.get("/{job_id}/logs")
async def get_logs(job_id: str):
    """GET /decompose/{job_id}/logs — Job log file."""
    path = os.path.join(STORAGE_ROOT, job_id, "logs", "job.log")
    if not os.path.exists(path):
        raise HTTPException(404, "Logs not found")
    return FileResponse(path, media_type="text/plain")


@router.get("", response_model=list)
async def list_jobs():
    """GET /decompose — List all jobs."""
    jobs = get_all_jobs()
    return [
        {
            "job_id": j.job_id,
            "status": j.status.value,
            "progress": j.progress,
            "mode": j.mode.value,
            "filename": j.original_filename,
            "created_at": j.created_at.isoformat(),
        }
        for j in jobs
    ]


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """DELETE /decompose/{job_id} — Clean up a job and its files."""
    from .engine import _jobs, _job_data
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")

    # Remove files
    job_dir = os.path.join(STORAGE_ROOT, job_id)
    if os.path.exists(job_dir):
        shutil.rmtree(job_dir)

    # Remove from memory
    _jobs.pop(job_id, None)
    _job_data.pop(job_id, None)

    return {"message": f"Job {job_id} deleted"}


# ─── OPTIMIZATION ENDPOINTS ──────────────────────────────────

@router.get("/presets/binaural")
async def get_binaural_presets():
    """GET /decompose/presets/binaural — List available brainwave presets."""
    from .binaural_injector import BRAINWAVE_PRESETS, SOLFEGGIO_FREQUENCIES
    return {
        "presets": [
            {"id": k, **v} for k, v in BRAINWAVE_PRESETS.items()
        ],
        "solfeggio": [
            {"freq": k, "label": v} for k, v in SOLFEGGIO_FREQUENCIES.items()
        ],
    }


@router.post("/advisor/recommend")
async def advisor_recommend(req: dict):
    """
    POST /decompose/advisor/recommend
    Analyze session description and recommend optimal frequencies.
    Body: {"description": "Sesión para superar trauma y mejorar autoestima"}
    """
    from .frequency_advisor import analyze_session_description

    description = req.get("description", "")
    recommendation = analyze_session_description(description)
    return recommendation


@router.post("/{job_id}/optimize")
async def optimize_audio(job_id: str, req: dict):
    """
    POST /decompose/{job_id}/optimize
    Full optimization: center voice + inject binaural + inject solfeggio.
    Body: {binaural_preset, binaural_volume_db, solfeggio_freqs, center_voice, ...}
    """
    from .binaural_injector import full_optimize

    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(409, "Job must be completed before optimization")

    # Get input path
    data = _job_data.get(job_id, {})
    input_path = os.path.join(STORAGE_ROOT, job_id, "input", "original.wav")
    if not os.path.exists(input_path):
        raise HTTPException(404, "Original audio not found")

    # Output path
    output_path = os.path.join(STORAGE_ROOT, job_id, "optimized.wav")

    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: full_optimize(
                audio_path=input_path,
                output_path=output_path,
                binaural_preset=req.get("binaural_preset", "hypnosis"),
                binaural_volume_db=req.get("binaural_volume_db", -18),
                solfeggio_freqs=req.get("solfeggio_freqs", []),
                solfeggio_volume_db=req.get("solfeggio_volume_db", -24),
                center_voice=req.get("center_voice", True),
            )
        )
        data["optimized_path"] = output_path

        # Auto-copy to user's downloads folder (Scaricati)
        import shutil
        from datetime import datetime
        downloads_dir = os.path.expanduser("~/Scaricati")
        if os.path.isdir(downloads_dir):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            preset_name = req.get("binaural_preset", "optimized")
            dest_filename = f"deconstructor_{preset_name}_{timestamp}.wav"
            dest_path = os.path.join(downloads_dir, dest_filename)
            shutil.copy2(output_path, dest_path)
            result["saved_to"] = dest_path
            logger.info(f"Optimized WAV copied to: {dest_path}")
        else:
            result["saved_to"] = output_path

        logger.info(f"Optimization complete: {result}")
        return result
    except Exception as e:
        logger.error(f"Optimization failed: {e}")
        raise HTTPException(500, f"Optimization failed: {str(e)}")


@router.post("/{job_id}/inject_binaural")
async def inject_binaural_endpoint(job_id: str, req: dict):
    """POST — Inject a binaural beat into the original audio."""
    from .binaural_injector import inject_binaural

    input_path = os.path.join(STORAGE_ROOT, job_id, "input", "original.wav")
    if not os.path.exists(input_path):
        raise HTTPException(404, "Original audio not found")

    output_path = os.path.join(STORAGE_ROOT, job_id, "optimized.wav")

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: inject_binaural(
                input_path, output_path,
                preset=req.get("preset"),
                beat_hz=req.get("beat_hz"),
                carrier_hz=req.get("carrier_hz"),
                volume_db=req.get("volume_db", -18),
            )
        )
        return {"status": "ok", "output": output_path}
    except Exception as e:
        raise HTTPException(500, str(e))


@router.post("/{job_id}/inject_solfeggio")
async def inject_solfeggio_endpoint(job_id: str, req: dict):
    """POST — Inject solfeggio frequencies into the original audio."""
    from .binaural_injector import inject_solfeggio

    input_path = os.path.join(STORAGE_ROOT, job_id, "input", "original.wav")
    if not os.path.exists(input_path):
        raise HTTPException(404, "Original audio not found")

    output_path = os.path.join(STORAGE_ROOT, job_id, "optimized.wav")

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: inject_solfeggio(
                input_path, output_path,
                frequencies=req.get("frequencies", [528]),
                volume_db=req.get("volume_db", -24),
            )
        )
        return {"status": "ok", "output": output_path}
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/{job_id}/optimized")
async def download_optimized(job_id: str):
    """GET — Download the optimized audio file."""
    path = os.path.join(STORAGE_ROOT, job_id, "optimized.wav")
    if not os.path.exists(path):
        raise HTTPException(404, "Optimized audio not found. Run optimization first.")
    return FileResponse(
        path,
        media_type="application/octet-stream",
        filename=f"{job_id}_optimized.wav",
        headers={"Content-Disposition": f'attachment; filename="{job_id}_optimized.wav"'},
    )

