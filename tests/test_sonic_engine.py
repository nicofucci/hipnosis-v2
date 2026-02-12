import sys
import os
import numpy as np
import scipy.io.wavfile as wavfile

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.sonic.trance_engine import TranceGenerator
from src.sonic.session_composer import compose_deep_induction

def test_generate_demo():
    print("🧪 Starting Sonic Engine Test...")
    
    # 1. Setup
    generator = TranceGenerator(sample_rate=44100)
    
    # 2. Compose "Mini" Deep Induction (30 seconds total for test)
    # We cheat the duration to make it fast
    # Real duration_min=10.0 -> 600s. We want 30s so duration_min=0.5
    print("🎼 Composing Session...")
    stages = compose_deep_induction(duration_min=0.5, goal="DEEP_TRANCE")
    
    print(f"   -> Created {len(stages)} stages.")
    for i, s in enumerate(stages):
        print(f"      Stage {i+1}: {s.name} ({s.duration_sec}s) | {s.beat_start_hz}Hz -> {s.beat_end_hz}Hz")
    
    # 3. Generate
    print("🎹 Synthesizing Audio (DSP)...")
    audio_buffer = generator.generate_session(stages)
    
    print(f"   -> Generated Buffer Shape: {audio_buffer.shape}")
    print(f"   -> Duration: {len(audio_buffer)/44100:.2f}s")
    
    # 4. Save
    output_path = "demo_deep_trance_30s.wav"
    print(f"💾 Saving to {output_path}...")
    
    # Normalize to 16-bit PCM for standard player compatibility
    # Float32 -1.0 to 1.0 -> Int16 -32767 to 32767
    valid_audio = np.clip(audio_buffer, -1.0, 1.0)
    pcm_audio = (valid_audio * 32767).astype(np.int16)
    
    wavfile.write(output_path, 44100, pcm_audio)
    print("✅ Done!")

if __name__ == "__main__":
    test_generate_demo()
