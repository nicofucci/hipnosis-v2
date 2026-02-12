"""
REALITY ENGINE ANALYZER - MODULE 2: TEMPORAL GEOMETRY
Analiza la estructura temporal, Phi Point y Fibonacci.
"""

import numpy as np
import librosa
from dataclasses import dataclass

@dataclass
class TemporalResult:
    duration_sec: float
    climax_time_sec: float
    climax_ratio: float # calc / duration (Target 0.618)
    phi_compliant: bool
    fibonacci_events: list # Timestamps of detected changes approx fib
    
def analyze_temporal_structure(y: np.ndarray, sr: int) -> TemporalResult:
    duration = len(y) / sr
    
    # 1. Detect Climax (Peak RMS Energy)
    # Hop len for RMS checks (1 sec windows)
    hop_length = sr # 1 sec
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop_length)
    times = librosa.times_like(rms, sr=sr, hop_length=hop_length)
    
    # Max Energy Time
    peak_idx = np.argmax(rms[0])
    peak_time_sec = times[peak_idx]
    
    ratio = peak_time_sec / duration if duration > 0 else 0
    
    # Tolerance for Phi (10%)
    phi = 0.618
    is_phi = abs(ratio - phi) < 0.1
    
    # 2. Fibonacci Textures
    # Analyze onset density or spectral flux changes?
    # Let's check Spectral Flux peaks (Novelty)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_times = librosa.times_like(onset_env, sr=sr)
    
    # Find major events (changes)
    from scipy.signal import find_peaks
    peaks, _ = find_peaks(onset_env, height=np.mean(onset_env) + np.std(onset_env), distance=sr*10)
    event_times = onset_times[peaks]
    
    fib_sequence = [60, 120, 180, 300, 480, 780] # In seconds (1,2,3,5,8,13 min)
    
    matches = []
    for fib_t in fib_sequence:
        # Check if there's an event near fib_t (+- 10s)
        if fib_t > duration: break
        
        near = [t for t in event_times if abs(t - fib_t) < 15.0]
        if near:
            matches.append(fib_t)
            
    return TemporalResult(
        duration_sec=duration,
        climax_time_sec=peak_time_sec,
        climax_ratio=ratio,
        phi_compliant=is_phi,
        fibonacci_events=matches
    )
