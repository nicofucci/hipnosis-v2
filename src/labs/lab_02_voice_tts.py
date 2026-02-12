import os
import time
import numpy as np
import soundfile as sf
from scipy import signal

# Defines
CACHE_DIR = "storage/voice_cache"
OUTPUT_DIR = "storage/sessions"
SAMPLE_RATE = 48000  # Arch Standard

def ensure_tts_model():
    """
    Simulates checking/downloading the TTS model.
    For Phase 0 Lab, we default to MOCK to ensure pipeline validation 
    without heavy dependency issues on Windows/Py3.12.
    """
    try:
        import importlib.util
        if importlib.util.find_spec("TTS") is None:
             raise ImportError("TTS module not installed")
             
        from TTS.api import TTS
        print("🤖 Initializing Coqui TTS...")
        device = "cpu"
        tts = TTS(model_name="tts_models/en/ljspeech/glow-tts", progress_bar=False, gpu=False)
        return tts
    except ImportError:
        print("⚠️  TTS Library not found (Skipped for Phase 0 Core Lab).")
        print("   -> Using AUDIO MOCK generator to validate pipeline architecture.")
        return None
    except Exception as e:
        print(f"⚠️ TTS Init Error: {e}")
        return None

def post_process_voice(audio_data, sr):
    """
    Apply 'Hypnotic' chain:
    1. Resample to 48kHz (if needed)
    2. Pitch shift / Slow down (simulated via resampling speed change here for simplicity)
    3. EQ (Low pass to remove harshness)
    """
    print("   -> Applying Voice Chain: Slowing down & EQ...")
    
    # 1. Slow down by resampling (Primitive 'tape' effect: lowers pitch and speed)
    # Slow down by 10% -> 0.9 speed
    speed_factor = 0.9
    new_len = int(len(audio_data) / speed_factor)
    processed = signal.resample(audio_data, new_len)
    
    # 2. Simple Low Pass Filter (Butterworth) to soften voice (remove > 7kHz)
    sos = signal.butter(10, 7000, 'lp', fs=sr * speed_factor, output='sos')
    processed = signal.sosfilt(sos, processed)
    
    return processed

def run_lab():
    print("🧪 LAB 02: VOICE GENERATION & POST-PROCESS")
    print("==========================================")
    
    text_input = "Relax deeply... and let go of all tension."
    filename = "lab_02_voice_test.wav"
    out_path = os.path.join(OUTPUT_DIR, filename)
    
    # 1. Generate Raw TTS
    print(f"📝 Input Text: '{text_input}'")
    
    tts = ensure_tts_model()
    
    if tts:
        # TTS Gen
        temp_file = os.path.join(CACHE_DIR, "temp_tts.wav")
        tts.tts_to_file(text=text_input, file_path=temp_file)
        
        # Load back for processing
        data, fs = sf.read(temp_file)
        print(f"   -> Generated Raw: {fs}Hz, Len: {len(data)} samples")
        
        # Resample to 48k if needed for processing consistency
        if fs != SAMPLE_RATE:
            number_of_samples = round(len(data) * float(SAMPLE_RATE) / fs)
            data = signal.resample(data, number_of_samples)
        
        # 2. Post-Process
        final_data = post_process_voice(data, SAMPLE_RATE)
        
        # 3. Save
        sf.write(out_path, final_data, SAMPLE_RATE, subtype='PCM_24')
        print(f"\n✅ SUCCESS: Voice rendered to {out_path}")
        
    else:
        print("\n⚠️  TTS Engine unavailable. Creating MOCK voice file for Architecture check.")
        # Create a "Voice-like" noise burst modulated to prove pipeline works
        duration = 3
        t = np.linspace(0, duration, SAMPLE_RATE * duration)
        mock_voice = np.random.normal(0, 0.1, len(t)) * np.exp(-3*t) # Decaying noise
        sf.write(out_path, mock_voice, SAMPLE_RATE, subtype='PCM_24')
        print(f"   [MOCK] Saved placeholder to {out_path}")

if __name__ == "__main__":
    run_lab()
