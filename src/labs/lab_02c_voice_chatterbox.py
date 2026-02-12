import os
import time
import torch
import soundfile as sf
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

# CONFIG
OUTPUT_DIR = "storage/sessions"
SAMPLE_RATE = 24000 # Chatterbox default usually, will update dynamically
TEXT_INPUT = "Hola. Tómate un momento para respirar profundamente. Siente cómo tu cuerpo se relaja completamente. Soy tu asistente de Hipnosis, ahora con voz de alta fidelidad."
VOICE_ID = "af_sarah" # Will default or use None for main model if not multi-speaker specific

def ensure_output_dir():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def run_chatterbox_lab():
    print("🎙️ LAB 02c: CHATTERBOX HIGH-FIDELITY (RTX 4070 EDITION)")
    print("=======================================================")
    
    ensure_output_dir()
    
    # 1. Device Info
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"   🖥️  Device: {device.upper()} ({torch.cuda.get_device_name(0) if device=='cuda' else 'CPU'})")
    if device == "cuda":
        print(f"   🚀 BF16 Support: {torch.cuda.is_bf16_supported()}")

    try:
        # 2. Load Model
        print("\n   ⬇️  Loading Chatterbox Model (this may download weights)...")
        start_load = time.time()
        # Use Standard ChatterboxTTS (English/mixed) or Multilingual if needed. 
        # For now, standard is safer for 'ChatterboxTTS'.
        model = ChatterboxTTS.from_pretrained(device=device)
        print(f"   ✅ Model loaded in {time.time() - start_load:.2f}s")
        
        # 3. Generate Audio
        print(f"\n   📝 Synthesizing: '{TEXT_INPUT}'")
        start_gen = time.time()
        
        # Generate
        # Note: If model supports multilingual, we might need language tags, 
        # but base ChatterboxTTS is usually English-focused or auto-detect.
        # Let's try basic generation.
        wav = model.generate(TEXT_INPUT)
        
        gen_time = time.time() - start_gen
        print(f"   ⚡ Generated in {gen_time:.2f}s")
        
        # 4. Save
        out_filename = "lab_02c_chatterbox_hifi.wav"
        out_path = os.path.join(OUTPUT_DIR, out_filename)
        
        # wav is a torch tensor. ta.save expects (filepath, src, sample_rate)
        # model.sr provides the sample rate
        ta.save(out_path, wav.cpu(), model.sr)
        
        print(f"   ✅ Audio saved to: {out_path}")
        print(f"   📊 Sample Rate: {model.sr}")
        
    except Exception as e:
        print(f"\n   ❌ Critical Error in Chatterbox Lab: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_chatterbox_lab()
