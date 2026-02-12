"""
DECONSTRUCTOR — GOLD ARCHITECTURE: Data Models
Pydantic models for Jobs, Manifests, and Analysis Results.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"
    SEPARATING = "separating"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    ERROR = "error"


class JobMode(str, Enum):
    QUICK = "quick"       # 2-stem (vocals + no_vocals), tiny whisper
    QUALITY = "quality"   # 4-stem (vocals, drums, bass, other), large-v3 whisper


class AudioInfo(BaseModel):
    duration_sec: float = 0.0
    sample_rate: int = 44100
    channels: int = 2
    bit_depth: int = 16


class HardwareInfo(BaseModel):
    device: str = "cpu"
    gpu_name: Optional[str] = None


class Timings(BaseModel):
    separation_sec: float = 0.0
    transcription_sec: float = 0.0
    analysis_sec: float = 0.0
    total_sec: float = 0.0


class ModelsUsed(BaseModel):
    demucs: str = "htdemucs"
    whisper: str = "tiny"


class Manifest(BaseModel):
    """Manifest.json — Full metadata for the job (telemetry + benchmarking)."""
    job_id: str
    mode: str
    models: ModelsUsed = ModelsUsed()
    audio_info: AudioInfo = AudioInfo()
    timings: Timings = Timings()
    hardware: HardwareInfo = HardwareInfo()


class TranscriptionSegment(BaseModel):
    start: float
    end: float
    text: str


class BandEnergy(BaseModel):
    sub: float = 0.0       # 20-60 Hz
    bass: float = 0.0      # 60-250 Hz
    low_mids: float = 0.0  # 250-500 Hz
    mids: float = 0.0      # 500-2000 Hz
    upper_mids: float = 0.0 # 2k-4k Hz
    presence: float = 0.0  # 4k-6k Hz
    brilliance: float = 0.0 # 6k-20k Hz


class SolfeggioDetection(BaseModel):
    frequency: float
    detected: bool
    energy_db: float = -100.0


class BinauralInfo(BaseModel):
    beat_hz: float = 0.0
    brainwave_state: str = "Unknown"  # Delta, Theta, Alpha, Beta, Gamma
    phase_coherence: float = 0.0


class VoiceEngineSuggestions(BaseModel):
    de_esser: str = "off"
    eq_low_cut: str = "80Hz"
    compressor_ratio: str = "2:1"
    reverb: str = "off"


class AnalysisReport(BaseModel):
    """analysis_report.json — Full spectral and temporal analysis."""
    sibilance_score: float = 0.0
    bass_energy: float = 0.0
    dynamic_range_db: float = 0.0
    bands: BandEnergy = BandEnergy()
    solfeggio: List[SolfeggioDetection] = []
    binaural: BinauralInfo = BinauralInfo()
    dominant_frequencies: List[float] = []
    voice_suggestions: VoiceEngineSuggestions = VoiceEngineSuggestions()
    # Spectrogram data for frontend visualization (base64 PNG or raw data)
    spectrogram_path: Optional[str] = None
    waveform_path: Optional[str] = None


class StemPaths(BaseModel):
    vocals: Optional[str] = None
    music: Optional[str] = None
    drums: Optional[str] = None
    bass: Optional[str] = None


class TranscriptionResult(BaseModel):
    text: str = ""
    segments: List[TranscriptionSegment] = []


class DeconstructorJob(BaseModel):
    """Main Job model — state persisted to disk."""
    job_id: str
    status: JobStatus = JobStatus.QUEUED
    progress: int = 0  # 0-100
    current_step: str = "Waiting in queue..."
    mode: JobMode = JobMode.QUICK
    original_filename: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    elapsed_time: float = 0.0
    error_message: Optional[str] = None


class DecomposeResponse(BaseModel):
    job_id: str
    status: str
    estimated_time_sec: int = 45


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: int
    current_step: str
    elapsed_time: float


class JobResultResponse(BaseModel):
    stems: StemPaths
    transcription: TranscriptionResult
    analysis_summary: AnalysisReport          # Stems analysis
    original_analysis: AnalysisReport = AnalysisReport()  # Original audio (pre-separation)
    voice_engine_suggestions: VoiceEngineSuggestions


# ─── OPTIMIZATION MODELS ─────────────────────────────────────

class BinauralPreset(str, Enum):
    DEEP_SLEEP = "deep_sleep"
    HEALING = "healing"
    HYPNOSIS = "hypnosis"
    MEDITATION = "meditation"
    CREATIVITY = "creativity"
    RELAXATION = "relaxation"
    CALM_FOCUS = "calm_focus"
    FOCUS = "focus"
    ALERTNESS = "alertness"
    SUPER_LEARNING = "super_learning"
    PEAK_AWARENESS = "peak_awareness"


class OptimizationRequest(BaseModel):
    binaural_preset: str = "hypnosis"
    binaural_volume_db: float = -18
    carrier_hz: Optional[float] = None
    solfeggio_freqs: List[int] = []
    solfeggio_volume_db: float = -24
    center_voice: bool = True
    stereo_width: float = 1.0  # 1.0 = unchanged


class OptimizationResult(BaseModel):
    output_path: str
    steps: List[str] = []
    binaural: Dict[str, Any] = {}
    solfeggio: List[int] = []
    duration_sec: float = 0.0

