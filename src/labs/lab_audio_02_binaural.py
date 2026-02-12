"""
LAB 02: PRUEBA DE RENDERIZADO BINAURAL
Valida la creación de un beat binaural Theta (6Hz) estéreo usando RenderEngine.
Salida esperada: WAV estéreo 32-bit float con L=200Hz, R=206Hz.
"""

import logging
import os
import soundfile as sf
import numpy as np

# Imports de proyecto (Ejecutar con python -m src.labs.lab_audio_02_binaural)
from src.core.contracts import MixPlan, TrackSpec, MasteringSpec
from src.audio.render_engine import RenderEngine

OUTPUT_DIR = "outputs/audio_lab"
FILENAME = "lab02_binaural_theta_6hz.wav"

def run():
    print("--- LAB 02: RENDER BINAURAL THETA ---")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, FILENAME)
    
    # 1. Definir MixPlan
    # Carrier 200Hz, Beat 6Hz (Theta) -> R = 206Hz
    track_binaural = TrackSpec(
        type='binaural',
        source_type='generator',
        source_ref='gen:binaural:200.0:6.0',
        start_ms=0,
        gain_db=-6.0, # Headroom
        pan=0.0,
        loop=False,
        duck_group=1
    )
    
    mix_plan = MixPlan(
        tracks=[track_binaural],
        mastering=MasteringSpec(
            target_lufs=-16.0, # No inplementado estricto aun, usara Peak -1.0
            true_peak_db=-1.0,
            fade_in_sec=1.0,
            fade_out_sec=1.0
        )
    )
    
    # 2. Renderizar (10 segundos)
    duration = 10.0
    engine = RenderEngine()
    
    print(f"Renderizando Binaural 200Hz+6Hz ({duration}s)...")
    audio = engine.render_mix(mix_plan, duration)
    
    # 3. Validaciones
    print(f"Shape Output: {audio.shape}")
    print(f"Peak Amplitude: {np.max(np.abs(audio)):.4f}")
    
    if audio.shape[1] != 2:
        print("❌ FALLO: No es estéreo.")
        return

    # 4. Exportar
    engine.export_wav(audio, out_path)
    
    # 5. Info
    info = sf.info(out_path)
    print(f"\n📋 WAV INFO: {info.frames} frames, {info.samplerate}Hz, {info.channels}ch, {info.subtype}")
    
    if info.channels == 2 and info.subtype == 'FLOAT':
        print("\n✅ LAB 02 COMPLETADO EXITOSAMENTE")
    else:
        print("\n⚠️ ADVERTENCIA: Formato no óptimo.")

if __name__ == "__main__":
    run()
