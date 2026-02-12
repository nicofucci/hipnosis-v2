
import os
import sys
import numpy as np
import soundfile as sf
import logging

# Setup path
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec, ScriptContext

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TestModular")

def create_dummy_wav(filename, duration=5.0, sr=48000, freq=440.0):
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # Stereo sine wave
    audio = 0.5 * np.sin(2 * np.pi * freq * t)
    audio = np.column_stack((audio, audio))
    sf.write(filename, audio, sr)
    print(f"Created dummy file: {filename}")
    return os.path.abspath(filename)

def test_modular_render():
    print("--- Testing Modular Render ---")
    
    # 1. Create dummy inputs
    os.makedirs("test_storage", exist_ok=True)
    voice_file_rel = "test_storage/voice_input.wav"
    sonic_file_rel = "test_storage/sonic_input.wav"
    
    voice_file = create_dummy_wav(voice_file_rel, duration=5.0, freq=300.0)
    sonic_file = create_dummy_wav(sonic_file_rel, duration=10.0, freq=100.0)
    
    output_path = "test_storage/modular_output.wav"
    
    # 2. Setup Renderer
    renderer = AudioRenderer(sample_rate=48000)
    
    # 3. Define Plan with External Sonic File
    # Note: source_ref usually comes with 'file:' prefix from main.py logic or is handled by renderer
    sonic_track = TrackSpec(
        type="music",
        source_type="file",
        source_ref=f"file:{sonic_file_rel}",
        gain_db=-3.0,
        duck_group=1,
        start_ms=0,
        pan=0.0,
        loop=True
    )
    
    plan = MixPlan(tracks=[sonic_track])
    
    # 4. Load Voice File to pass as array (simulating main.py logic)
    import librosa
    voice_audio, _ = librosa.load(voice_file, sr=48000, mono=False)
    if voice_audio.ndim == 2: voice_audio = voice_audio.T # (N, 2)
    
    # 5. Render
    try:
        renderer.render_mix(
            mix_plan=plan,
            script_text="Testing modular workflow.",
            output_path=output_path,
            context=None,
            duration_sec=15.0, # Longer than inputs to test looping (sonic) and padding (voice)
            external_voice_audio=voice_audio,
            mastering_options={"sidechain": True, "pitch_shift": False}
        )
        print("Render successful!")
        
        if os.path.exists(output_path):
            info = sf.info(output_path)
            print(f"Output generated: {output_path}")
            print(f"Duration: {info.duration}s (Expected ~15s)")
            print(f"Channels: {info.channels}")
            print(f"Sample Rate: {info.samplerate}")
        else:
            print("Error: Output file not found.")
            
    except Exception as e:
        print(f"Render Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_modular_render()
