
import os
import sys
import numpy as np
import soundfile as sf
# Add project root
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec, ScriptContext

def test_generation():
    print("Testing generation duration...")
    
    # Mock MixPlan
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
    
    # Mock Renderer
    renderer = AudioRenderer(sample_rate=48000)
    
    # Short text (should trigger 12s bug if not fixed)
    script_text = "Testing duration."
    
    output_path = "storage/test_duration.wav"
    os.makedirs("storage", exist_ok=True)
    
    renderer.render_mix(
        mix_plan=plan,
        script_text=script_text,
        output_path=output_path,
        context=ScriptContext(user_name="Tester", preferred_place="Test"),
        use_cloud_voice=False, 
        use_vocoder=False
    )
    
    # Check Duration
    data, sr = sf.read(output_path)
    duration = len(data) / sr
    print(f"Generated Duration: {duration} seconds")
    
    if duration < 1000:
        print("FAIL: Duration too short!")
        sys.exit(1)
    else:
        print("SUCCESS: Duration is correct.")

if __name__ == "__main__":
    test_generation()
