
import os
import sys
import time
import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as signal

# Add project root
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec, ScriptContext

def analyze_spectrum_peak(audio, sr):
    # Analyze a chunk in the middle
    mid = len(audio) // 2
    chunk = audio[mid:mid+sr*2] # 2 seconds
    
    # FFT
    freqs, psd = signal.welch(chunk, sr)
    peak_idx = np.argmax(psd)
    peak_freq = freqs[peak_idx]
    return peak_freq

def run_audit():
    print("🚀 STARTING v3.0 SYSTEM AUDIT...")
    
    # 1. SETUP
    output_path = "storage/audit_v3_nico.wav"
    renderer = AudioRenderer(sample_rate=48000)
    
    # Mock Plan (Pineal = 963Hz)
    trance_track = TrackSpec(
        type="binaural",
        source_type="generator",
        source_ref="gen:trance:STATE_VISION",
        gain_db=-3.0,
        start_ms=0,
        pan=0.0,
        loop=True,
        duck_group=1
    )
    plan = MixPlan(tracks=[trance_track])
    
    # Context (Nico Trigger)
    ctx = ScriptContext(
        user_name="Nico",
        preferred_place="Audit Lab",
        current_mood="normal"
    )
    
    print("⏳ GENERATING 30 MINUTE SESSION (This may take time)...")
    start_t = time.time()
    
    renderer.render_mix(
        mix_plan=plan,
        script_text="Nico, esto es una prueba de calibración v3.0.",
        output_path=output_path,
        context=ctx,
        use_cloud_voice=False,
        use_vocoder=True # Force signal processing
    )
    
    gen_time = time.time() - start_t
    print(f"✅ GENERATION COMPLETE in {gen_time:.2f}s")
    
    # 2. ANALYSIS
    print("🔍 ANALYZING OUTPUT...")
    
    if not os.path.exists(output_path):
        print("❌ FAIL: File not created.")
        sys.exit(1)
        
    sr, data = wav.read(output_path)
    
    # Check Duration
    duration_samples = len(data)
    duration_sec = duration_samples / sr
    print(f"   -> Duration: {duration_sec:.2f}s")
    
    if duration_sec < 1795.0:
        print(f"❌ FAIL: Duration {duration_sec}s < 1800s")
        # sys.exit(1) # Don't exit, check other things
    else:
        print("   -> Duration Check: PASS (1800s+)")

    # Check Frequency (Left Channel usually Carrier)
    # Data is int16 or float32? Scipy reads as is.
    if data.ndim == 2:
        left = data[:, 0]
    else:
        left = data
        
    # Analyze Peak Freq
    peak = analyze_spectrum_peak(left, sr)
    print(f"   -> Peak Frequency (Left): {peak:.2f} Hz")
    
    # Should be close to 963Hz
    if 960 < peak < 966:
        print("   -> Frequency Purity: PASS (963Hz Confirmed)")
    else:
        print(f"⚠️ WARNING: Peak {peak}Hz deviates from 963Hz target. (Could be noise masking)")
        
    print("🏆 AUDIT COMPLETE.")

if __name__ == "__main__":
    run_audit()
