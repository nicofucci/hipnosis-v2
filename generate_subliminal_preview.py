#!/usr/bin/env python3
"""
SUBLIMINAL CARRIER PREVIEW (15 seconds)
963Hz at -30dB (nearly inaudible) - entrainment without the buzz
Voice-forward mix with subtle brown noise bed
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer

def generate_subliminal_preview():
    print("\n" + "=" * 60)
    print("🌙 GENERATING SUBLIMINAL CARRIER PREVIEW (15 seconds)")
    print("=" * 60)
    
    # Config
    DURATION = 15.0
    SAMPLE_RATE = 48000
    
    # Short test script
    script_text = """
    Nico, respira profundamente.
    Siente la calma entrando en tu cuerpo.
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
    print(f"   Voice: {voice_dur:.2f}s")
    
    # 2. Apply Surgical Voice EQ
    print("\n🔧 Applying Surgical Voice EQ...")
    
    # HPF 80Hz (gentler than before)
    sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_hpf, voice_audio)
    
    # Gentle presence boost at 2.5kHz
    from scipy.signal import iirpeak
    b, a = iirpeak(2500 / (SAMPLE_RATE/2), Q=1.5)
    voice_audio = signal.lfilter(b, a, voice_audio) * 1.2  # +2dB
    
    print("   ✅ HPF 80Hz + Presence 2.5kHz")
    
    # 3. Generate SUBLIMINAL Binaural (VERY LOW)
    print("\n🌙 Generating SUBLIMINAL Binaural...")
    
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    # Pure 963Hz carrier with 7.83Hz binaural beat
    carrier_hz = 963.0
    beat_hz = 7.83
    
    freq_l = carrier_hz - (beat_hz / 2)
    freq_r = carrier_hz + (beat_hz / 2)
    
    # SUBLIMINAL level: -30dB = 0.0316
    carrier_gain = 0.03  # Almost inaudible
    
    tone_l = np.sin(2 * np.pi * freq_l * t) * carrier_gain
    tone_r = np.sin(2 * np.pi * freq_r * t) * carrier_gain
    
    print(f"   Carrier: 963Hz @ -30dB (subliminal)")
    print(f"   Beat: 7.83Hz Schumann")
    
    # 4. Generate WARM Sub-bass (prominent anchor)
    print("\n🔊 Generating Sub-bass Anchor...")
    
    sub_bass_hz = 45.0
    sub_bass_gain = 0.15  # -16dB (clearly felt)
    
    sub_bass = np.sin(2 * np.pi * sub_bass_hz * t) * sub_bass_gain
    
    print(f"   Sub-bass: 45Hz @ -16dB")
    
    # 5. Generate SOFT Brown Noise bed (warmth without harshness)
    print("\n🌫️  Generating Brown Noise Bed...")
    
    # Brown noise (1/f^2) - much warmer than pink
    white = np.random.randn(len(t))
    # Integrate twice for brown noise
    brown = np.cumsum(np.cumsum(white))
    # Normalize
    brown = brown / (np.max(np.abs(brown)) + 1e-9)
    # Very low level
    brown_gain = 0.03  # -30dB
    brown = brown * brown_gain
    
    # Heavy LPF to make it a deep rumble only
    sos_brown_lpf = signal.butter(4, 200, 'lp', fs=SAMPLE_RATE, output='sos')
    brown = signal.sosfilt(sos_brown_lpf, brown)
    
    print(f"   Brown noise: LPF 200Hz @ -30dB")
    
    # 6. Combine binaural layers
    binaural_l = tone_l + sub_bass + brown
    binaural_r = tone_r + sub_bass + brown
    
    binaural_stereo = np.column_stack((binaural_l, binaural_r))
    
    # 7. Prepare voice for mixing
    target_len = int(DURATION * SAMPLE_RATE)
    
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio
    
    # Pad voice to duration
    if len(voice_stereo) < target_len:
        padding = np.zeros((target_len - len(voice_stereo), 2))
        voice_stereo = np.vstack((voice_stereo, padding))
    else:
        voice_stereo = voice_stereo[:target_len]
    
    # 8. Simple mix (no aggressive ducking needed - binaural is subliminal)
    print("\n🎛️  Final Mix (Voice-Forward)...")
    
    # Voice LOUD (+3dB), binaural subliminal
    final_mix = (voice_stereo * 1.4) + (binaural_stereo * 1.0)
    
    # Normalize to -1dB peak
    max_val = np.max(np.abs(final_mix))
    target_peak = 0.89
    if max_val > target_peak:
        final_mix = final_mix * (target_peak / max_val)
    
    # 9. Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/preview_subliminal_{timestamp}.wav"
    
    sf.write(output_path, final_mix, SAMPLE_RATE, subtype='PCM_24')
    
    print(f"\n💾 PREVIEW SAVED: {output_path}")
    print("=" * 60)
    print("📊 SPECS:")
    print(f"   🎤 Voice: LOUD (+3dB) - Protagonista")
    print(f"   🌙 Carrier 963Hz: SUBLIMINAL (-30dB)")
    print(f"   🔊 Sub-bass 45Hz: FELT (-16dB)")
    print(f"   🌫️  Brown Noise: WARMTH (-30dB, LPF 200Hz)")
    print(f"   Result: Sin zumbido, solo voz + sensación corporal")
    print("=" * 60)
    
    return output_path

if __name__ == "__main__":
    generate_subliminal_preview()
