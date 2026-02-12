#!/usr/bin/env python3
"""
OPTIMIZED PREVIEW v2 (15 seconds)
- Native Spanish masculine voice
- Carrier at -25dB (barely audible)
- All fixes applied
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer

def generate_optimized_preview():
    print("\n" + "=" * 70)
    print("🎯 GENERATING OPTIMIZED PREVIEW v2")
    print("    Native Spanish Voice + Carrier -25dB")
    print("=" * 70)
    
    # Config
    DURATION = 15.0
    SAMPLE_RATE = 48000
    
    # Native Spanish masculine voices from ElevenLabs:
    # - "onwK4e9ZLuTAKqWW03F9" = Daniel (Spanish)
    # - "pNInz6obpgDQGcFmaJgB" = Adam (good Spanish)
    # - "ErXwobaYiN019PkySvjV" = Antoni (Spanish male)
    VOICE_ID = "ErXwobaYiN019PkySvjV"  # Antoni - Spanish masculine
    
    # Script
    script_text = """
    [pausa de 2 segundos]
    Nico, respira profundamente.
    [pausa de 3 segundos]
    Siente la calma entrando en tu cuerpo.
    [pausa de 2 segundos]
    """
    
    # Initialize
    renderer = AudioRenderer(sample_rate=SAMPLE_RATE)
    
    # 1. Generate Voice with Spanish voice
    print(f"\n🎤 Generating Voice (Spanish Masculine: {VOICE_ID})...")
    voice_audio = renderer._generate_cloud_voice(
        script_text, 
        voice_id=VOICE_ID
    )
    
    voice_dur = len(voice_audio) / SAMPLE_RATE
    print(f"   Voice duration: {voice_dur:.2f}s")
    
    # 2. Voice Processing
    print("\n🔧 Voice Processing...")
    
    # HPF 80Hz
    sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_hpf, voice_audio)
    
    # Gentle presence boost 2kHz
    from scipy.signal import iirpeak
    b, a = iirpeak(2000 / (SAMPLE_RATE/2), Q=1.0)
    voice_audio = signal.lfilter(b, a, voice_audio) * 1.1
    
    # LPF 7kHz
    sos_lpf = signal.butter(2, 7000, 'lp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_lpf, voice_audio)
    
    print("   ✅ HPF 80Hz + Presence 2kHz + LPF 7kHz")
    
    # 3. BARELY AUDIBLE Binaural: -25dB
    print("\n🌙 Generating Binaural at -25dB (barely audible)...")
    
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    carrier_hz = 963.0
    beat_hz = 7.83
    
    freq_l = carrier_hz - (beat_hz / 2)
    freq_r = carrier_hz + (beat_hz / 2)
    
    # -25dB = 0.056 linear
    carrier_gain = 0.056
    
    tone_l = np.sin(2 * np.pi * freq_l * t) * carrier_gain
    tone_r = np.sin(2 * np.pi * freq_r * t) * carrier_gain
    
    print(f"   Carrier: 963Hz @ -25dB")
    print(f"   Beat: 7.83Hz Schumann")
    
    # 4. Sub-bass
    sub_bass = np.sin(2 * np.pi * 45.0 * t) * 0.10  # -20dB
    print(f"   Sub-bass: 45Hz @ -20dB")
    
    # 5. Subtle brown noise
    white = np.random.randn(len(t))
    brown = np.cumsum(white)
    brown = brown / (np.max(np.abs(brown)) + 1e-9)
    sos_brown = signal.butter(4, 150, 'lp', fs=SAMPLE_RATE, output='sos')
    brown = signal.sosfilt(sos_brown, brown) * 0.03  # -30dB
    print(f"   Brown noise: -30dB LPF 150Hz")
    
    # 6. Combine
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
    
    # 8. Smart Sidechain
    print("\n🎚️  Smart Sidechain...")
    
    voice_mono = np.mean(np.abs(voice_stereo), axis=1)
    sos_env = signal.butter(1, 8, 'lp', fs=SAMPLE_RATE, output='sos')
    envelope = signal.sosfilt(sos_env, voice_mono)
    envelope = np.clip(envelope * 5.0, 0, 1.0)
    
    ducking = 1.0 - (envelope * 0.5)
    ducking = np.clip(ducking, 0.5, 1.0)
    
    binaural_stereo[:, 0] *= ducking
    binaural_stereo[:, 1] *= ducking
    
    # 9. Volume contour
    fade_in = int(1.0 * SAMPLE_RATE)
    fade_out = int(2.0 * SAMPLE_RATE)
    
    contour = np.ones(target_len)
    contour[:fade_in] = np.linspace(0.3, 1.0, fade_in)
    contour[-fade_out:] = np.linspace(1.0, 0.2, fade_out)
    
    binaural_stereo *= contour[:, np.newaxis]
    
    # 10. Final Mix - Voice VERY prominent
    print("\n🎛️  Final Mix (Voice +6dB over binaural)...")
    
    final_mix = (voice_stereo * 1.0) + (binaural_stereo * 0.5)
    
    # Normalize
    max_val = np.max(np.abs(final_mix))
    if max_val > 0.89:
        final_mix = final_mix * (0.89 / max_val)
    
    # 11. Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/preview_optimized_{timestamp}.wav"
    
    sf.write(output_path, final_mix, SAMPLE_RATE, subtype='PCM_24')
    
    print(f"\n💾 SAVED: {output_path}")
    print("=" * 70)
    print("📊 FINAL SPECS:")
    print(f"   🎤 Voice: Spanish Masculine (Antoni)")
    print(f"   🌙 Carrier: 963Hz @ -25dB (barely audible)")
    print(f"   🔊 Sub-bass: 45Hz @ -20dB")
    print(f"   🎚️  Mix: Voice +6dB over background")
    print("=" * 70)
    
    return output_path

if __name__ == "__main__":
    generate_optimized_preview()
