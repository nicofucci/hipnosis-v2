"""
DECONSTRUCTOR — GOLD ARCHITECTURE: Deep Analyzer
Full spectral, temporal, and frequency analysis for visualization.
"""

import os
import logging
import numpy as np
import librosa
import soundfile as sf
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, hilbert

from .models import (
    AnalysisReport, BandEnergy, SolfeggioDetection,
    BinauralInfo, VoiceEngineSuggestions
)

logger = logging.getLogger("Deconstructor.Analyzer")

# Standard Solfeggio frequencies
SOLFEGGIO_FREQUENCIES = [
    174.0, 285.0, 396.0, 417.0, 528.0, 639.0, 741.0, 852.0, 963.0
]

BAND_DEFINITIONS = {
    'sub':        (20, 60),
    'bass':       (60, 250),
    'low_mids':   (250, 500),
    'mids':       (500, 2000),
    'upper_mids': (2000, 4000),
    'presence':   (4000, 6000),
    'brilliance': (6000, 20000),
}


def analyze_stems(
    output_dir: str,
    vocals_path: str = None,
    music_path: str = None,
    drums_path: str = None,
    bass_path: str = None,
    prefix: str = "",
) -> AnalysisReport:
    """
    Run full analysis on audio files.
    prefix: if set, prepends to visualization filenames (e.g. 'original_spectrogram.png').
    Returns an AnalysisReport with all metrics + visualization paths.
    """
    report = AnalysisReport()
    analysis_dir = output_dir  # Engine already provides the analysis directory
    os.makedirs(analysis_dir, exist_ok=True)

    # --- BAND ENERGY (from music or full mix) ---
    ref_path = music_path or vocals_path
    if ref_path and os.path.exists(ref_path):
        try:
            y, sr = librosa.load(ref_path, sr=None)
            report.bands = _compute_band_energy(y, sr)
            report.dynamic_range_db = _compute_dynamic_range(y)
            report.dominant_frequencies = _detect_dominant_frequencies(y, sr)
        except Exception as e:
            logger.error(f"Music analysis failed: {e}")

    # --- VOCALS ANALYSIS ---
    if vocals_path and os.path.exists(vocals_path):
        try:
            y_voc, sr = librosa.load(vocals_path, sr=None)
            report.sibilance_score = _compute_sibilance(y_voc, sr)
            report.voice_suggestions = _suggest_voice_settings(
                report.sibilance_score, report.bands, report.dynamic_range_db
            )
        except Exception as e:
            logger.error(f"Vocals analysis failed: {e}")

    # --- SOLFEGGIO DETECTION (from full mix if possible) ---
    full_path = music_path or vocals_path
    if full_path and os.path.exists(full_path):
        try:
            y_full, sr = librosa.load(full_path, sr=None)
            report.solfeggio = _detect_solfeggio(y_full, sr)
        except Exception as e:
            logger.error(f"Solfeggio detection failed: {e}")

    # --- BINAURAL DETECTION (stereo analysis) ---
    stereo_path = music_path or vocals_path
    if stereo_path and os.path.exists(stereo_path):
        try:
            y_stereo, sr = sf.read(stereo_path)
            if y_stereo.ndim == 2 and y_stereo.shape[1] >= 2:
                report.binaural = _detect_binaural(y_stereo, sr)
        except Exception as e:
            logger.error(f"Binaural detection failed: {e}")

    # --- BASS ENERGY ---
    if bass_path and os.path.exists(bass_path):
        try:
            y_bass, sr = librosa.load(bass_path, sr=None)
            rms = float(np.mean(librosa.feature.rms(y=y_bass)))
            report.bass_energy = rms
        except Exception as e:
            logger.error(f"Bass analysis failed: {e}")

    # --- GENERATE VISUALIZATIONS ---
    spec_name = f"{prefix}_spectrogram.png" if prefix else "spectrogram.png"
    wave_name = f"{prefix}_waveform.png" if prefix else "waveform.png"
    try:
        report.spectrogram_path = _generate_spectrogram(
            ref_path, analysis_dir, spec_name
        )
        report.waveform_path = _generate_waveform(
            ref_path, analysis_dir, wave_name
        )
    except Exception as e:
        logger.error(f"Visualization generation failed: {e}")

    # Save report
    report_path = os.path.join(analysis_dir, "analysis_report.json")
    with open(report_path, "w") as f:
        f.write(report.model_dump_json(indent=2))

    logger.info(f"Analysis complete → {report_path}")
    return report


# ─── PRIVATE HELPERS ─────────────────────────────────────────────

def _compute_band_energy(y: np.ndarray, sr: int) -> BandEnergy:
    """Compute energy per frequency band."""
    spec = np.abs(librosa.stft(y, n_fft=4096))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)

    band_values = {}
    for name, (lo, hi) in BAND_DEFINITIONS.items():
        idx = np.where((freqs >= lo) & (freqs <= hi))[0]
        if len(idx) > 0:
            energy = float(np.mean(spec[idx, :]))
            band_values[name] = round(energy, 6)
        else:
            band_values[name] = 0.0

    return BandEnergy(**band_values)


def _compute_dynamic_range(y: np.ndarray) -> float:
    """Dynamic range in dB (peak-to-RMS ratio)."""
    rms = np.sqrt(np.mean(y**2))
    peak = np.max(np.abs(y))
    if rms < 1e-10:
        return 0.0
    return round(float(20 * np.log10(peak / rms)), 2)


def _compute_sibilance(y_voc: np.ndarray, sr: int) -> float:
    """Sibilance ratio (5k-8k energy vs total)."""
    spec = np.abs(librosa.stft(y_voc, n_fft=4096))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)

    idx_sib = np.where((freqs >= 5000) & (freqs <= 8000))[0]
    sib_energy = float(np.mean(spec[idx_sib, :])) if len(idx_sib) > 0 else 0.0
    total_energy = float(np.mean(spec)) + 1e-10

    return round(sib_energy / total_energy, 4)


def _detect_dominant_frequencies(y: np.ndarray, sr: int, top_n: int = 10) -> list:
    """Detect the top N dominant frequencies using high-res FFT."""
    n_fft = 65536  # ~0.67 Hz resolution at 44.1k
    S = np.abs(librosa.stft(y, n_fft=n_fft))
    mean_spec = np.mean(S, axis=1)
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

    # Normalize to dB
    ref = np.max(mean_spec) + 1e-10
    spec_db = librosa.amplitude_to_db(mean_spec, ref=ref)

    # Find peaks above -30dB
    peaks, properties = find_peaks(spec_db, height=-30, distance=50)

    if len(peaks) == 0:
        return []

    # Sort by height (loudest first)
    heights = properties['peak_heights']
    sorted_idx = np.argsort(heights)[::-1][:top_n]
    peak_freqs = freqs[peaks[sorted_idx]]

    return [round(float(f), 1) for f in peak_freqs]


def _detect_solfeggio(
    y: np.ndarray, sr: int, tolerance: float = 1.0
) -> list:
    """Check for presence of standard Solfeggio frequencies."""
    n_fft = 65536
    S = np.abs(librosa.stft(y, n_fft=n_fft))
    mean_spec = np.mean(S, axis=1)
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    ref = np.max(mean_spec) + 1e-10
    spec_db = librosa.amplitude_to_db(mean_spec, ref=ref)

    results = []
    for target in SOLFEGGIO_FREQUENCIES:
        idx = np.argmin(np.abs(freqs - target))
        energy = float(spec_db[idx])
        detected = energy > -40  # threshold
        results.append(SolfeggioDetection(
            frequency=target,
            detected=detected,
            energy_db=round(energy, 2)
        ))

    return results


def _detect_binaural(y_stereo: np.ndarray, sr: int) -> BinauralInfo:
    """Detect binaural beat frequency from stereo phase difference."""
    L = y_stereo[:, 0]
    R = y_stereo[:, 1]

    # Analyze middle 10 seconds
    mid = len(L) // 2
    chunk = sr * 10
    start = max(0, mid - chunk // 2)
    end = min(len(L), start + chunk)
    L_chunk = L[start:end]
    R_chunk = R[start:end]

    if len(L_chunk) < sr:
        return BinauralInfo()

    # Hilbert transform for instantaneous phase
    H_L = hilbert(L_chunk)
    H_R = hilbert(R_chunk)

    phase_L = np.unwrap(np.angle(H_L))
    phase_R = np.unwrap(np.angle(H_R))

    phase_diff = phase_R - phase_L
    dt = 1.0 / sr
    inst_freq = np.diff(phase_diff) / (2 * np.pi * dt)

    mean_beat = float(np.median(np.abs(inst_freq)))

    # Classify brainwave state
    state = "Unknown"
    if 0.5 <= mean_beat < 4:
        state = "Delta"
    elif 4 <= mean_beat < 8:
        state = "Theta"
    elif 8 <= mean_beat < 12:
        state = "Alpha"
    elif 12 <= mean_beat < 30:
        state = "Beta"
    elif mean_beat >= 30:
        state = "Gamma"

    # Phase coherence
    corr = float(np.corrcoef(L_chunk, R_chunk)[0, 1])

    return BinauralInfo(
        beat_hz=round(mean_beat, 2),
        brainwave_state=state,
        phase_coherence=round(corr, 4)
    )


def _suggest_voice_settings(
    sibilance: float, bands: BandEnergy, dynamic_range: float
) -> VoiceEngineSuggestions:
    """Auto-suggest Voice Engine DSP settings based on analysis."""
    suggestions = VoiceEngineSuggestions()

    if sibilance > 0.6:
        suggestions.de_esser = "activate"
    elif sibilance > 0.4:
        suggestions.de_esser = "gentle"

    if bands.sub > 0.01:
        suggestions.eq_low_cut = "60Hz"
    else:
        suggestions.eq_low_cut = "80Hz"

    if dynamic_range > 12:
        suggestions.compressor_ratio = "4:1"
    elif dynamic_range > 8:
        suggestions.compressor_ratio = "3:1"
    else:
        suggestions.compressor_ratio = "2:1"

    return suggestions


# ─── VISUALIZATION GENERATORS ────────────────────────────────────

def _generate_spectrogram(audio_path: str, output_dir: str, filename: str) -> str:
    """Generate a high-quality spectrogram PNG."""
    if not audio_path or not os.path.exists(audio_path):
        return None

    y, sr = librosa.load(audio_path, sr=None)
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=256, fmax=sr // 2)
    S_db = librosa.power_to_db(S, ref=np.max)

    fig, ax = plt.subplots(figsize=(16, 6), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    librosa.display.specshow(
        S_db, sr=sr, x_axis='time', y_axis='mel',
        fmax=sr // 2, ax=ax, cmap='magma'
    )
    ax.set_xlabel('Tiempo (s)', color='white', fontsize=12)
    ax.set_ylabel('Frecuencia (Hz)', color='white', fontsize=12)
    ax.tick_params(colors='white')

    cbar = fig.colorbar(ax.collections[0], ax=ax, format='%+2.0f dB')
    cbar.ax.yaxis.set_tick_params(color='white')
    cbar.ax.tick_params(labelcolor='white')

    path = os.path.join(output_dir, filename)
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='#0a0a0a')
    plt.close(fig)
    return path


def _generate_waveform(audio_path: str, output_dir: str, filename: str) -> str:
    """Generate a waveform visualization PNG."""
    if not audio_path or not os.path.exists(audio_path):
        return None

    y, sr = librosa.load(audio_path, sr=None)
    duration = len(y) / sr
    t = np.linspace(0, duration, len(y))

    fig, ax = plt.subplots(figsize=(16, 3), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    # Downsample for fast rendering
    step = max(1, len(y) // 10000)
    ax.fill_between(
        t[::step], y[::step], alpha=0.7,
        color='#00ff88', linewidth=0.5
    )
    ax.axhline(0, color='#333333', linewidth=0.5)
    ax.set_xlim(0, duration)
    ax.set_ylim(-1, 1)
    ax.set_xlabel('Tiempo (s)', color='white', fontsize=10)
    ax.tick_params(colors='white')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#333333')
    ax.spines['bottom'].set_color('#333333')

    path = os.path.join(output_dir, filename)
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='#0a0a0a')
    plt.close(fig)
    return path
