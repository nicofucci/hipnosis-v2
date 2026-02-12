#!/usr/bin/env python3
"""
GENERATE TRACK 3: ABUNDANCE FLOW (888Hz)
Standard: Elite Performance (30 Minutes)
Protocolo de Fuerza Bruta.
"""

import sys
import os
import time
import numpy as np
import soundfile as sf
from datetime import datetime

# Add project root to path
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer
from src.sonic.trance_engine import TranceGenerator
from src.sonic.trance_presets import get_trance_profile
from src.core.contracts import SessionPlan
from src.sonic.trance_engine import SessionStage

def generate_abundance_session():
    print("\n" + "=" * 80)
    print("💰 GENERATING TRACK 3: ABUNDANCE FLOW (30 MIN)")
    print("=" * 80)
    
    # 1. CONFIGURATION (STRICT)
    TARGET_DURATION = 1800.0  # 30.00s Strict
    SAMPLE_RATE = 48000
    PROFILE_KEY = "STATE_MARKET_MODE" # 888Hz (Abundance/Alpha)
    VOICE_ID = "TxGEqnHWrfWFTfGW9XjX" # Liam (Deep & Calm)
    
    print(f"   Target Duration: {TARGET_DURATION}s")
    print(f"   Profile: {PROFILE_KEY} (888Hz)")
    print(f"   Mode: ELITE FORCE (Pure Genome)")
    
    # 2. SCRIPT (Designed for 30 min with Pauses)
    script_text = """
    [pausa de 10 segundos]
    Abre tu mente al flujo infinito del universo.
    [pausa de 30 segundos]
    Siente la frecuencia de 888 Hertz vibrando en cada átomo de tu ser.
    [pausa de 60 segundos]
    Eres un imán para la abundancia. La prosperidad es tu estado natural.
    [pausa de 2 minutos]
    Disuelve cualquier creencia de escasez.
    El universo es ilimitado, y tú eres parte de él.
    [pausa de 3 minutos]
    Visualiza oportunidades doradas llegando a ti desde todas las direcciones.
    [pausa de 5 minutos]
    Siente la gratitud por todo lo que ya tienes, y por todo lo que viene.
    La gratitud multiplica la abundancia.
    [pausa de 5 minutos]
    Tu valor es infinito.
    Mereces toda la riqueza, todo el amor, toda la alegría.
    [pausa de 5 minutos]
    Acepta tu poder para crear la realidad que deseas.
    El dinero es energía, y fluye hacia ti libremente.
    [pausa de 3 minutos]
    Integra esta verdad en tu subconsciente.
    Soy abundancia. Soy prosperidad. Soy éxito.
    [pausa de 60 segundos]
    Regresa al aquí y ahora, cargado de energía positiva.
    [pausa de 30 segundos]
    Despierta a tu nueva realidad de riqueza ilimitada.
    """
    
    # 3. INITIALIZE ENGINES
    renderer = AudioRenderer() # TTS + TimeStretch
    trance_engine = TranceGenerator(sample_rate=SAMPLE_RATE)
    
    # 4. GENERATE VOICE (TIME-STRETCH)
    print("\n🎤 Generating Voice Track (Time-Stretch)...")
    t0 = time.time()
    voice_audio = renderer._generate_cloud_voice(
        script_text, 
        voice_id=VOICE_ID,
        target_duration_sec=TARGET_DURATION
    )
    t_voice = time.time() - t0
    
    actual_voice_dur = len(voice_audio) / SAMPLE_RATE
    print(f"   Voice Generated: {actual_voice_dur:.2f}s (Gen Time: {t_voice:.2f}s)")
    
    if abs(actual_voice_dur - TARGET_DURATION) > 0.1:
        print("⚠️  WARNING: Voice Time-Stretch deviation > 0.1s")
    else:
        print("✅ Voice Synchronized")

    # 5. GENERATE TRANCE (888Hz PURE)
    print("\n🎵 Generating Trance Engine (888Hz Pure)...")
    profile = get_trance_profile(PROFILE_KEY)
    
    # Verify PURE Genome is active
    if profile.genome.density < 0.3:
        print("   ✅ GENOME_PURE Verified")
    else:
        print(f"   ⚠️  WARNING: Profile genome does not look PURE (Dens: {profile.genome.density})")

    t0 = time.time()
    trance_audio = trance_engine.generate_trance_session(
        profile, 
        duration_sec=TARGET_DURATION
    )
    t_trance = time.time() - t0
    
    actual_trance_dur = len(trance_audio) / SAMPLE_RATE
    print(f"   Trance Generated: {actual_trance_dur:.2f}s (Gen Time: {t_trance:.2f}s)")
    
    # 5.1 POST-PROCESSING: FORCE PHI CLIMAX
    phi_time = TARGET_DURATION * 0.618
    print(f"\n🚀 APPLYING PHI BOOST at {phi_time:.1f}s")
    
    n_samples = len(trance_audio)
    t_axis = np.linspace(0, actual_trance_dur, n_samples)
    
    sigma = 30.0 # Spread
    phi_boost = 1.0 + 0.3 * np.exp(-0.5 * ((t_axis - phi_time) / sigma)**2)
    
    trance_audio[:, 0] *= phi_boost
    trance_audio[:, 1] *= phi_boost
    
    print("   ✅ Phi Boost Applied (Peak 1.3x)")
    
    # 6. MIXING
    print("\n🎛️  Mixing...")
    min_len = min(len(voice_audio), len(trance_audio))
    voice_audio = voice_audio[:min_len]
    trance_audio = trance_audio[:min_len]
    
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio
        
    final_mix = (voice_stereo * 0.9) + (trance_audio * 0.7)
    
    # Normalize
    max_val = np.max(np.abs(final_mix))
    if max_val > 0.98:
        final_mix = final_mix * (0.98 / max_val)
        
    # 7. EXPORT
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"track_03_abundance_888hz_{timestamp}.wav"
    output_path = os.path.join("storage", output_filename)
    
    sf.write(output_path, final_mix, SAMPLE_RATE)
    
    print(f"\n💾 EXPORT COMPLETE: {output_path}")
    print(f"   File Size: {os.path.getsize(output_path)/1e6:.2f} MB")
    
    return output_path

if __name__ == "__main__":
    generate_abundance_session()
