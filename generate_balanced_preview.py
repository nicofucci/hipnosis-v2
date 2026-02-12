#!/usr/bin/env python3
"""
BALANCED AUDIO PREVIEW (15 seconds)
"Goldilocks" configuration: Audible enough to register, quiet enough to be comfortable
Fixes: Dynamic Range, Carrier Level, Voice Processing
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer

def generate_balanced_preview():
    print("\n" + "=" * 70)
    print("⚖️  GENERATING BALANCED AUDIO PREVIEW (15 seconds)")
    print("    Goldilocks Config: Audible but Comfortable")
    print("=" * 70)
    
    # Config
    DURATION = 15.0
    SAMPLE_RATE = 48000
    
    # Script with EXPLICIT PAUSES for dynamic range
    script_text = """
    [pausa de 2 segundos]
    Nico, respira profundamente.
    [pausa de 3 segundos]
    Siente la calma entrando en tu cuerpo.
    [pausa de 2 segundos]
    """
    
    # Initialize
    renderer = AudioRenderer(sample_rate=SAMPLE_RATE)
    
    # 1. Generate Voice
    print("\n🎤 Generating Voice (ElevenLabs)...")
    voice_audio = renderer._generate_cloud_voice(
        script_text, 
        voice_id="TxGEqnHWrfWFTfGW9XjX"
    )
    
    voice_dur = len(voice_audio) / SAMPLE_RATE
    print(f"   Voice duration: {voice_dur:.2f}s")
    
    # 2. Voice Processing (Hypnotic optimization)
    print("\n🔧 Voice Processing Chain...")
    
    # HPF 80Hz
    sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_hpf, voice_audio)
    
    # Presence boost 2kHz (gentler than 3kHz)
    from scipy.signal import iirpeak
    b, a = iirpeak(2000 / (SAMPLE_RATE/2), Q=1.0)
    voice_audio = signal.lfilter(b, a, voice_audio) * 1.15
    
    # LPF 6kHz (remove sibilance)
    sos_lpf = signal.butter(2, 6000, 'lp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_lpf, voice_audio)
    
    print("   ✅ HPF 80Hz + Presence 2kHz + LPF 6kHz")
    
    # 3. GOLDILOCKS Binaural: -20dB carrier (between -16 harsh and -30 undetectable)
    print("\n🎯 Generating GOLDILOCKS Binaural (-20dB)...")
    
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    carrier_hz = 963.0
    beat_hz = 7.83
    
    freq_l = carrier_hz - (beat_hz / 2)
    freq_r = carrier_hz + (beat_hz / 2)
    
    # -20dB = 0.1 linear
    carrier_gain = 0.10
    
    tone_l = np.sin(2 * np.pi * freq_l * t) * carrier_gain
    tone_r = np.sin(2 * np.pi * freq_r * t) * carrier_gain
    
    print(f"   Carrier: 963Hz @ -20dB (Goldilocks)")
    print(f"   Beat: 7.83Hz Schumann")
    
    # 4. Sub-bass (felt, not heard)
    sub_bass = np.sin(2 * np.pi * 45.0 * t) * 0.12  # -18dB
    print(f"   Sub-bass: 45Hz @ -18dB")
    
    # 5. Brown noise texture (very subtle warmth)
    white = np.random.randn(len(t))
    brown = np.cumsum(white)
    brown = brown / (np.max(np.abs(brown)) + 1e-9)
    
    # Heavy LPF for deep rumble only
    sos_brown = signal.butter(4, 150, 'lp', fs=SAMPLE_RATE, output='sos')
    brown = signal.sosfilt(sos_brown, brown) * 0.04  # -28dB
    print(f"   Brown noise: LPF 150Hz @ -28dB")
    
    # 6. Combine binaural layers
    binaural_l = tone_l + sub_bass + brown
    binaural_r = tone_r + sub_bass + brown
    binaural_stereo = np.column_stack((binaural_l, binaural_r))
    
    # 7. Prepare voice
    target_len = int(DURATION * SAMPLE_RATE)
    
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio
    
    if len(voice_stereo) < target_len:
        padding = np.zeros((target_len - len(voice_stereo), 2))
        voice_stereo = np.vstack((voice_stereo, padding))
    else:
        voice_stereo = voice_stereo[:target_len]
    
    # 8. SMART SIDECHAIN (Moderate ducking)
    print("\n🎚️  Applying Smart Sidechain...")
    
    voice_mono = np.mean(np.abs(voice_stereo), axis=1)
    sos_env = signal.butter(1, 8, 'lp', fs=SAMPLE_RATE, output='sos')
    envelope = signal.sosfilt(sos_env, voice_mono)
    envelope = np.clip(envelope * 5.0, 0, 1.0)
    
    # When voice: binaural at 40%. When silent: binaural at 100%
    ducking = 1.0 - (envelope * 0.6)
    ducking = np.clip(ducking, 0.4, 1.0)
    
    binaural_stereo[:, 0] *= ducking
    binaural_stereo[:, 1] *= ducking
    
    print("   ✅ Ducking: -8dB when voice active")
    
    # 9. DYNAMIC VOLUME CONTOUR (for range)
    print("\n📈 Applying Volume Contour...")
    
    # Intro fade in (first 1s), outro fade out (last 2s)
    fade_in_samples = int(1.0 * SAMPLE_RATE)
    fade_out_samples = int(2.0 * SAMPLE_RATE)
    
    contour = np.ones(target_len)
    
    # Fade in
    contour[:fade_in_samples] = np.linspace(0.3, 1.0, fade_in_samples)
    # Fade out
    contour[-fade_out_samples:] = np.linspace(1.0, 0.2, fade_out_samples)
    
    # Apply to binaural only (voice stays constant)
    binaural_stereo *= contour[:, np.newaxis]
    
    print("   ✅ Intro fade-in + Outro fade-out")
    
    # 10. Final Mix
    print("\n🎛️  Final Mix...")
    
    # Voice at full volume, binaural at calculated levels
    final_mix = (voice_stereo * 0.95) + (binaural_stereo * 0.7)
    
    # Normalize to -1dB
    max_val = np.max(np.abs(final_mix))
    if max_val > 0.89:
        final_mix = final_mix * (0.89 / max_val)
    
    # 11. Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/preview_balanced_{timestamp}.wav"
    
    sf.write(output_path, final_mix, SAMPLE_RATE, subtype='PCM_24')
    
    print(f"\n💾 PREVIEW SAVED: {output_path}")
    print("=" * 70)
    print("📊 BALANCED SPECS:")
    print(f"   🎤 Voice: Clear, processed (HPF+Presence+LPF)")
    print(f"   🎯 Carrier 963Hz: -20dB (Goldilocks)")
    print(f"   🔊 Sub-bass 45Hz: -18dB (felt)")
    print(f"   🌫️  Brown Noise: -28dB (warmth)")
    print(f"   🎚️  Sidechain: -8dB (smart ducking)")
    print(f"   📈 Contour: Fade in/out (dynamic range)")
    print("=" * 70)
    
    return output_path

if __name__ == "__main__":
    generate_balanced_preview()
