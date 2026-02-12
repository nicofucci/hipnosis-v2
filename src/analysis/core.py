"""
REALITY ENGINE ANALYZER - CORE ORCHESTRATOR
Punto de entrada principal.
"""

import sys
import os
import librosa
import numpy as np

# Add src to path if needed or assume installed
sys.path.append(os.getcwd())

from src.analysis.spectral import analyze_solfeggio, calculate_binaural_beat, detect_strong_frequencies, SpectralResult
from src.analysis.temporal import analyze_temporal_structure
from src.analysis.voice import analyze_voice_qualities
from src.analysis.report import generate_visual_report

def analyze_session(file_path: str, output_dir: str = "analysis_output"):
    print(f"🔍 Analyzing: {file_path}")
    
    # Load Audio
    # Load stereo
    try:
        y, sr = librosa.load(file_path, sr=None, mono=False)
    except Exception as e:
        print(f"Error loading audio: {e}")
        return {"verdict": "ERROR_LOAD", "status": "error"}
    
    if y.ndim == 1:
        # Mono -> Fake Stereo
        y_left = y
        y_right = y
    else:
        y_left = y[0]
        y_right = y[1]
    
    # Mix for spectral
    y_mono = librosa.to_mono(y)
    
    # 1. Spectral
    print("... Running Module 1: Spectral Scanner")
    solfeggio = analyze_solfeggio(y_mono, sr)
    beat, state = calculate_binaural_beat(y_left, y_right, sr)
    peaks = detect_strong_frequencies(y_mono, sr)
    
    spec_res = SpectralResult(
        solfeggio_found=solfeggio,
        dominant_frequencies=peaks,
        beat_frequency_mean=beat,
        brainwave_state=state,
        phase_coherence_score=0.0
    )
    
    # 2. Temporal
    print("... Running Module 2: Temporal Geometry")
    temp_res = analyze_temporal_structure(y_mono, sr)
    
    # 3. Voice
    print("... Running Module 3: Voice Bioacoustics")
    # Ideally should use source separation or if we know segments.
    # We pass full mix as proxy
    voice_res = analyze_voice_qualities(y_mono, y_mono, sr)
    
    results = {
        'spectral': spec_res,
        'temporal': temp_res,
        'voice': voice_res
    }
    
    # 4. Report
    print("... Generating Report")
    verdict = generate_visual_report(y_mono, sr, results, output_dir)
    
    print(f"✅ Analysis Complete. Verdict: {verdict}")
    print(f"📁 Report saved to: {output_dir}/report.md")
    
    # Filter Peaks: Take top 5 strongest or just first 5 detected?
    # detect_strong_frequencies returns all peaks > -40dB.
    # Let's return sorted list (numeric)
    sorted_peaks = sorted(peaks)
    
    # Purity Check: specific to last requested freq if possible, but here generic.
    # We check if 963 is present.
    has_963 = any(abs(f - 963.0) < 1.0 for f in peaks)
    
    # Return metrics for API
    return {
        "verdict": verdict,
        "phi_ratio": round(temp_res.climax_ratio, 3) if temp_res else 0,
        "purity_963": has_963,
        "state": spec_res.brainwave_state,
        "peaks": [f"{round(f, 1)} Hz" for f in sorted_peaks[:10]] # Top 10 frequencies
    }
    
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/analysis/core.py <audio_file>")
    else:
        analyze_session(sys.argv[1])
