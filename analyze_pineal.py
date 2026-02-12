import os
import sys
import numpy as np
import librosa
import json
import soundfile as sf

# Add src to path
sys.path.append(os.path.abspath("src"))

from analysis.spectral import calculate_binaural_beat, detect_strong_frequencies

def analyze_pineal():
    # Find the latest file
    recordings_dir = "storage/recordings"
    files = [f for f in os.listdir(recordings_dir) if "session_pineal_activation_20min_" in f and f.endswith(".wav") and "_voice_raw" not in f]
    if not files:
        print("❌ No pineal session found.")
        return
        
    latest_file = sorted(files)[-1]
    file_path = os.path.join(recordings_dir, latest_file)
    
    print(f"🔍 Analyzing Pineal Session: {file_path}")
    
    # Load audio (middle 30s)
    offset = 60
    duration = 30
    
    try:
        y, sr = librosa.load(file_path, sr=None, offset=offset, duration=duration, mono=False)
    except Exception as e:
        print(f"Error loading audio: {e}")
        return

    results = {}
    
    # 1. Binaural Beat Check (Theta 4.0Hz target)
    print("🧠 Checking Brainwave State (Target: 4.0Hz Theta)...")
    if y.ndim == 2:
        beat, state = calculate_binaural_beat(y[0], y[1], sr)
        results['binaural_beat'] = {
            "hz": float(beat),
            "state": state,
            "target": 4.0
        }
    else:
        results['binaural_beat'] = "Mono (Error)"

    # 2. Solfeggio Check (963Hz, 852Hz, 528Hz)
    print("✨ Checking Solfeggio Frequencies...")
    y_mono = librosa.to_mono(y)
    detected_freqs = detect_strong_frequencies(y_mono, sr)
    
    targets = [963.0, 852.0, 528.0]
    found_solf = {}
    for t in targets:
        # Check if any peak is within 1Hz
        match = any(abs(f - t) < 1.0 for f in detected_freqs)
        found_solf[str(t)] = match
        
    results['solfeggios'] = found_solf

    # 3. Phi Pulse (1.618Hz)
    print("💓 Checking Phi Pulse (1.618Hz)...")
    hop_length = 512
    env = librosa.feature.rms(y=y_mono, frame_length=2048, hop_length=hop_length)[0]
    env = env - np.mean(env) 
    env_spec = np.abs(np.fft.rfft(env))
    env_freqs = np.fft.rfftfreq(len(env), d=hop_length/sr)
    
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
    print(f"FILE_PATH={file_path}")

if __name__ == "__main__":
    analyze_pineal()
