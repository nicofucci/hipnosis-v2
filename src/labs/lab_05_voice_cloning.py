"""
LAB 05: VOICE CLONING (HYPNOTIC SEED)
Estrategia de dos pasos:
1. Generar audio "semilla" sintético lento con EdgeTTS (Azure).
2. Usar esa semilla como referencia para Chatterbox (Neural HF).
"""

import asyncio
import os
import soundfile as sf
import torch
from chatterbox.tts import ChatterboxTTS

# Configuración
OUTPUT_DIR = "storage/sessions"
SEED_FILENAME = "seed_hypnotic_base.mp3"
FINAL_FILENAME = "lab_05_hypnotic_cloned.wav"

# Texto de prueba (Hipnosis)
TEXT_INPUT = "Cierra los ojos... y siente cómo el peso de tu cuerpo... se hunde más y más... en una relajación profunda... y total."

async def generate_seed():
    """Genera la voz base lenta usando EdgeTTS."""
    print("🌱 Generando Semilla Hipnótica (EdgeTTS)...")
    import edge_tts
    
    # Configuración: Voz masculina profunda, ritmo lento, tono bajo
    voice = "es-ES-AlvaroNeural" 
    rate = "-35%" 
    pitch = "-5Hz"
    
    communicate = edge_tts.Communicate(TEXT_INPUT, voice, rate=rate, pitch=pitch)
    
    out_path = os.path.join(OUTPUT_DIR, SEED_FILENAME)
    await communicate.save(out_path)
    print(f"   ✅ Semilla guardada en: {out_path}")
    return out_path

def run_cloning(seed_path):
    """Usa la semilla para generar voz de alta fidelidad con Chatterbox."""
    print("\n🧬 Clonando Voz con Chatterbox (RTX 4070)...")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChatterboxTTS.from_pretrained(device=device)
    
    # Generar usando la semilla como audio_prompt_path
    # Nota: audio_prompt_path le dice a Chatterbox qué voz imitar.
    wav = model.generate(
        TEXT_INPUT,
        audio_prompt_path=seed_path,
        temperature=0.7, # Creatividad baja para mantener estabilidad
        top_p=0.9
    )
    
    out_path = os.path.join(OUTPUT_DIR, FINAL_FILENAME)
    # Chatterbox devuelve tensor, necesitamos guardar con torchaudio o scipy
    import torchaudio
    torchaudio.save(out_path, wav.cpu(), model.sr)
    
    print(f"   ✨ Audio Final guardado en: {out_path}")

async def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    # Paso 1
    seed_path = await generate_seed()
    
    # Paso 2
    run_cloning(seed_path)

if __name__ == "__main__":
    asyncio.run(main())
