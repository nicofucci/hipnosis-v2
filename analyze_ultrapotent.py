import os
import sys
import numpy as np
import librosa
import json

# Add src to path
sys.path.append(os.path.abspath("src"))

from analysis.spectral import detect_strong_frequencies, calculate_binaural_beat

def analyze_ultrapotent():
    file_path = "storage/recordings/enhanced_20260210_210207_ULTRAPOTENTE.wav"
    
    if not os.path.exists(file_path):
        print(f"❌ File not found at {file_path}")
        return

    print(f"🔍 Analyzing Enhanced Session: {file_path}")
    
    # Load audio (first 60s is enough for spectral check, but let's do a segment from middle)
    # Loading 60s from minute 2 to avoid fade-in
    duration = 60
    offset = 120 
    
    try:
        y, sr = librosa.load(file_path, sr=None, offset=offset, duration=duration, mono=False)
    except Exception as e:
        print(f"Error loading audio: {e}")
        return

    results = {}
    
    # 1. Binaural Beat Check (Theta 5.5Hz target)
    print("🧠 Checking Brainwave State...")
    if y.ndim == 2:
        beat, state = calculate_binaural_beat(y[0], y[1], sr)
        results['binaural_beat'] = {
            "hz": float(beat),
            "state": state,
            "target": "Theta (5.5Hz)"
        }
    else:
        results['binaural_beat'] = "Mono (Error)"

    # 2. Solfeggio Check (528Hz, 963Hz)
    print("✨ Checking Solfeggio Frequencies...")
    y_mono = librosa.to_mono(y)
    detected_freqs = detect_strong_frequencies(y_mono, sr)
    
    targets = [528.0, 963.0, 888.0]
    found_solf = {}
    for t in targets:
        # Check if any peak is within 1Hz
        match = any(abs(f - t) < 1.0 for f in detected_freqs)
        found_solf[str(t)] = match
        
    results['solfeggios'] = found_solf

    # 3. Phi Pulse (Amplitude Modulation at 1.618Hz)
    print("💓 Checking Phi Pulse (1.618Hz)...")
    # Extract envelope
    hop_length = 512
    env = librosa.feature.rms(y=y_mono, frame_length=2048, hop_length=hop_length)[0]
    # FFT of envelope to find modulation frequency
    env = env - np.mean(env) # Remove DC
    env_spec = np.abs(np.fft.rfft(env))
    env_freqs = np.fft.rfftfreq(len(env), d=hop_length/sr)
    
    # Find peak in 1-3Hz range
    idx = np.where((env_freqs >= 1.0) & (env_freqs <= 3.0))[0]
    if len(idx) > 0:
        peak_idx = idx[np.argmax(env_spec[idx])]
        peak_freq = env_freqs[peak_idx]
        results['phi_pulse'] = {
            "hz": float(peak_freq),
            "target": 1.618,
            "match": bool(abs(peak_freq - 1.618) < 0.2)
        }
    else:
        results['phi_pulse'] = "Not detected"

    print("\n--- RESULTS ---")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    analyze_ultrapotent()
