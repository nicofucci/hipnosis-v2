
import os
import sys
import numpy as np
import librosa
import json
from scipy import signal

# Add src to path
sys.path.append(os.path.abspath("src"))

from analysis.spectral import calculate_binaural_beat, detect_strong_frequencies

def analyze_limitless():
    file_path = "storage/recordings/session_super_learning_30min_LIMITLESS.wav"
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    print(f"🔍 Analyzing Limitless Session: {file_path}")
    
    # Load audio (middle 60s to capture the trance bed)
    offset = 300 
    duration = 60
    
    try:
        y, sr = librosa.load(file_path, sr=None, offset=offset, duration=duration, mono=False)
    except Exception as e:
        print(f"Error loading audio: {e}")
        return

    results = {}
    
    # 1. Binaural Beat Check (Targets: Theta 6.0Hz or Gamma 40Hz)
    print("🧠 Checking Brainwave State (Targets: Theta 6.0Hz mixed with Gamma)...")
    if y.ndim == 2:
        beat, state = calculate_binaural_beat(y[0], y[1], sr)
        results['binaural_beat'] = {
            "hz": float(beat),
            "state": state,
            "target": "6.0 (Theta)"
        }
    else:
        results['binaural_beat'] = "Mono (Error)"

    # 2. Solfeggio Check (741Hz, 528Hz)
    print("✨ Checking Solfeggio Frequencies (741Hz, 528Hz)...")
    y_mono = librosa.to_mono(y)
    detected_freqs = detect_strong_frequencies(y_mono, sr)
    
    targets = [741.0, 528.0]
    found_solf = {}
    for t in targets:
        # Check if any peak is within 1.5Hz
        match = any(abs(f - t) < 1.5 for f in detected_freqs)
        found_solf[str(t)] = match
        
    results['solfeggios'] = found_solf

    # 3. Carrier Frequency Check (141.27 Hz - Mercury)
    print("🪐 Checking Planetary Carrier (141.27 Hz)...")
    carrier_match = any(abs(f - 141.27) < 1.0 for f in detected_freqs)
    results['carrier_mercury'] = {
        "hz": 141.27,
        "detected": carrier_match
    }

    # 4. Gamma Modulation Check (40Hz on 741Hz)
    print("⚡ Checking Gamma Modulation (40Hz)...")
    # Bandpass filter around 741Hz to analyze its envelope
    sos = signal.butter(4, [700, 780], 'bp', fs=sr, output='sos')
    y_741 = signal.sosfilt(sos, y_mono)
    
    # Envelope
    env = np.abs(signal.hilbert(y_741))
    env = env - np.mean(env)
    
    # FFT of Envelope
    env_spec = np.abs(np.fft.rfft(env))
    env_freqs = np.fft.rfftfreq(len(env), d=1/sr)
    
    # Look for 40Hz peak
    gamma_idx = np.where((env_freqs >= 35.0) & (env_freqs <= 45.0))[0]
    if len(gamma_idx) > 0:
        peak_idx = gamma_idx[np.argmax(env_spec[gamma_idx])]
        peak_freq = env_freqs[peak_idx]
        strength = env_spec[gamma_idx].max()
        results['gamma_modulation'] = {
            "hz": float(peak_freq),
            "target": 40.0,
            "match": bool(abs(peak_freq - 40.0) < 2.0),
            "strength": float(strength)
        }
    else:
        results['gamma_modulation'] = "Not detected"

    print("\n--- RESULTS ---")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    analyze_limitless()
