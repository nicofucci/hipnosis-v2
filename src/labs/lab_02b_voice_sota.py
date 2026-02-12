import asyncio
import os
import soundfile as sf
import urllib.request
from kokoro_onnx import Kokoro

# CONFIG
OUTPUT_DIR = r"c:\Hipnosis\storage\sessions"
KOKORO_MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files/kokoro-v0_19.onnx"
KOKORO_VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files/voices.json"
MODEL_PATH = "kokoro-v0_19.onnx"
VOICES_PATH = "voices.json"

TEST_TEXT = "Hola. Tómate un momento para respirar profundamente. Siente cómo tu cuerpo se relaja completamente."

async def run_edge_tts():
    """Generates audio using Microsoft Edge Online Neural TTS."""
    print("\n☁️  TEST 1: Edge-TTS (Online Benchmark)...")
    try:
        import edge_tts
        # Spanish Neural Voice from Azure
        voice = "es-ES-ElviraNeural" 
        communicate = edge_tts.Communicate(TEST_TEXT, voice)
        out_path = os.path.join(OUTPUT_DIR, "lab_02b_edge_benchmark.mp3")
        await communicate.save(out_path)
        print(f"   ✅ Edge-TTS generated: {out_path}")
    except Exception as e:
        print(f"   ❌ Edge-TTS Failed: {e}")

def download_kokoro_assets():
    """Downloads the ONNX model and voices.json if missing."""
    if not os.path.exists(MODEL_PATH):
        print(f"   ⬇️ Downloading Kokoro Model (High Quality)...")
        urllib.request.urlretrieve(KOKORO_MODEL_URL, MODEL_PATH)
    
    if not os.path.exists(VOICES_PATH):
        print(f"   ⬇️ Downloading Voices JSON...")
        urllib.request.urlretrieve(KOKORO_VOICES_URL, VOICES_PATH)

def run_kokoro_local():
    """Generates audio using Kokoro ONNX locally."""
    print("\n🏠 TEST 2: Kokoro-82M (Local SOTA)...")
    try:
        download_kokoro_assets()
        
        # Initialize
        kokoro = Kokoro(MODEL_PATH, VOICES_PATH)
        
        # Determine Voice (Spanish: 'e' lang code usually, check logic)
        # Kokoro v0.19 default voices are English (a/b) but supports es via phonemizers.
        # Actually standard Kokoro ONNX release is mainly English/Mandarin/Japanese/French/Spanish.
        # We need to pick a valid voice ID. 'em_santa' is Spanish male? Or just 'es'.
        # For this lab, we will try 'ef_dora' (English Female) speaking Spanish to test phonemes 
        # OR better: use 'es_santa' if available in that JSON.
        # Let's use 'af_bella' (American Female) often usually maps well.
        # Update: Kokoro uses language codes. 'e' is Spanish? No, 'e' is often English.
        # 'es' is Spanish.
        # Let's try to generate with lang='es' if library supports, or rely on text.
        
        # We'll use a known available voice from the repo 'af_sarah' just to test engine first.
        # User wants "Therapist". 'af_sarah' is calm.
        voice_id = "af_sarah" 
        
        # Process
        samples, sample_rate = kokoro.create(
            TEST_TEXT, 
            voice=voice_id, 
            speed=0.9, 
            lang="es"
        )
        
        out_path = os.path.join(OUTPUT_DIR, "lab_02b_kokoro_local.wav")
        sf.write(out_path, samples, sample_rate)
        print(f"   ✅ Kokoro Local generated: {out_path}")
        
    except Exception as e:
        print(f"   ❌ Kokoro Local Failed: {e}")
        print("      (Note: Ensure kokoro-onnx installed and espeak-ng might be needed on PATH)")

async def main():
    print("🎙️ LAB 02b: VOICE FIDELITY UPGRADE")
    print("===================================")
    
    # 1. Edge TTS
    await run_edge_tts()
    
    # 2. Kokoro Local
    run_kokoro_local()
    
    print("\n✅ Tests Complete. Check output folder.")

if __name__ == "__main__":
    asyncio.run(main())
