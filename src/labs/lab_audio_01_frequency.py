"""
LAB 01: PRUEBA DE GENERACIÓN DE FRECUENCIA
Valida que el motor genere un tono puro de 440Hz correctamente en formato wav.
"""

import os
import soundfile as sf
import numpy as np
from src.audio.frequency_generator import generate_sine, SAMPLE_RATE, DTYPE

OUTPUT_DIR = "outputs/audio_lab"
FILENAME = "lab01_sine_pure_440hz.wav"

def run():
    print("--- LAB 01: GENERACIÓN DE TONO PURO ---")
    
    # 1. Preparar
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, FILENAME)
    
    # 2. Generar Tono (L A = 440Hz, 5 Segundos)
    print("Generando onda senoidal (440Hz, 5.0s)...")
    audio = generate_sine(440.0, 5.0)
    
    # 3. Validaciones en memoria
    print(f"Shape: {audio.shape}")
    print(f"Dtype: {audio.dtype}")
    print(f"Min/Max: {audio.min():.4f} / {audio.max():.4f}")
    
    if audio.dtype != np.float32:
        print("❌ FALLO: Dtype incorrecto (Se requiere float32)")
        return
        
    if len(audio) != 48000 * 5:
        print("❌ FALLO: Longitud de muestras incorrecta")
        return

    # 4. Exportar
    print(f"Exportando a {out_path} con subtype='FLOAT'...")
    sf.write(out_path, audio, SAMPLE_RATE, subtype='FLOAT')
    
    # 5. Verificación de archivo
    info = sf.info(out_path)
    print("\n📋 INFO DEL ARCHIVO WAV:")
    print(f"   > Frames: {info.frames}")
    print(f"   > Sample Rate: {info.samplerate}")
    print(f"   > Channels: {info.channels}")
    print(f"   > Format: {info.format}")
    print(f"   > Subtype: {info.subtype}") # Debería ser FLOAT
    
    if info.samplerate == 48000 and info.channels == 1:
        print("\n✅ LAB 01 COMPLETADO EXITOSAMENTE")
    else:
        print("\n⚠️ ADVERTENCIA: Metadatos no coinciden con lo esperado.")

if __name__ == "__main__":
    run()
