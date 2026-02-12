"""
REALITY ENGINE ANALYZER - MODULE 1: SPECTRAL SCANNER
Escanea la integridad frecuencial y coherencia de fase.
"""

import numpy as np
import librosa
from dataclasses import dataclass
from typing import List, Dict, Tuple

@dataclass
class SpectralResult:
    solfeggio_found: Dict[float, bool]  # {528.0: True, ...}
    dominant_frequencies: List[float]
    beat_frequency_mean: float
    brainwave_state: str  # "Delta", "Theta", "Alpha", "Beta", "Unknown"
    phase_coherence_score: float # 0.0 - 1.0

def detect_strong_frequencies(y: np.ndarray, sr: int, tolerance: float = 0.5) -> List[float]:
    """
    Detects strong stationary frequencies (Peaks) > -40dB relative to max.
    Using high-res FFT.
    """
    # High resolution FFT
    n_fft = 65536 # ~0.6 Hz resolution at 44.1k
    S = np.abs(librosa.stft(y, n_fft=n_fft))
    
    # Average spectrum over time
    mean_spec = np.mean(S, axis=1)
    
    # Find peaks
    # We want precise peaks.
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    
    # Normalize
    ref = np.max(mean_spec)
    mean_spec_db = librosa.amplitude_to_db(mean_spec, ref=ref)
    
    # Threshold -40dB
    peak_indices = signal_find_peaks(mean_spec_db, height=-40, distance=50)
    
    found_freqs = freqs[peak_indices]
    return found_freqs.tolist()

def signal_find_peaks(x, height, distance):
    # Simple peak finding wrapper since scipy might be heavy to import just for this?
    # No, we have scipy.
    from scipy.signal import find_peaks
    peaks, _ = find_peaks(x, height=height, distance=distance)
    return peaks

def analyze_solfeggio(y: np.ndarray, sr: int, target_hz: List[float] = [528.0, 888.0, 963.0]) -> Dict[float, bool]:
    """
    Verifies existence of Solfeggio frequencies within +/- 0.5Hz tolerance.
    """
    detected = detect_strong_frequencies(y, sr)
    results = {}
    
    for target in target_hz:
        # Check if any detected freq is close to target
        # Using tolerance 0.5Hz because FFT bin width might be ~0.7Hz
        # We can use parabolic interpolation for better precision if needed.
        closest = min(detected, key=lambda x: abs(x - target)) if detected else 0
        match = abs(closest - target) <= 0.5
        results[target] = match
        
    return results

def calculate_binaural_beat(y_left: np.ndarray, y_right: np.ndarray, sr: int) -> Tuple[float, str]:
    """
    Calculates the 'Phantom Pulse' (Beat frequency) by analyzing 
    instantaneous phase difference derivative.
    """
    # Analytic signal (Hilbert)
    from scipy.signal import hilbert
    
    # Analyze a representative chunk (e.g. middle 10 seconds)
    mid_point = len(y_left) // 2
    duration_s = 10
    chunk_len = duration_s * sr
    start = max(0, mid_point - chunk_len // 2)
    end = start + chunk_len
    
    L = y_left[start:end]
    R = y_right[start:end]
    
    # Hilbert
    H_L = hilbert(L)
    H_R = hilbert(R)
    
    # Instantaneous Phase
    phase_L = np.unwrap(np.angle(H_L))
    phase_R = np.unwrap(np.angle(H_R))
    
    # Phase Difference
    phase_diff = phase_R - phase_L
    
    # Frequency of Phase Difference (Beat Freq)
    # d(phi)/dt = instantaneous freq
    # beat_hz = (diff[t] - diff[t-1]) / dt / 2pi
    
    dt = 1.0 / sr
    inst_freq = np.diff(phase_diff) / (2 * np.pi * dt)
    
    # Mean beat freq
    mean_beat = float(np.mean(np.abs(inst_freq)))
    
    # Classify
    state = "Unknown"
    if 0.5 <= mean_beat < 4: state = "Delta"
    elif 4 <= mean_beat < 8: state = "Theta"
    elif 8 <= mean_beat < 12: state = "Alpha"
    elif 12 <= mean_beat < 30: state = "Beta"
    elif mean_beat >= 30: state = "Gamma"
    
    return mean_beat, state

def analyze_phase_coherence(y_left: np.ndarray, y_right: np.ndarray) -> float:
    """
    Returns Mean Phase Coherence (0.0 to 1.0).
    Warning: Binaural beats are INTENTIONALLY incoherent (shifting phase).
    High coherence = Mono.
    We want controlled decoherence for binaural.
    But for 'Solfeggio' layers, they might be coherent.
    This metric is informative.
    """
    # Correlation coefficient
    corr = np.corrcoef(y_left, y_right)[0, 1]
    return float(corr)
