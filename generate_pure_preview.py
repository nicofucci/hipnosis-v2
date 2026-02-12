#!/usr/bin/env python3
"""
GENOME_PURE PREVIEW (15 seconds)
Clean audio: Pure binaural, aggressive ducking, surgical EQ
No pink noise - only pure Schumann resonance
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer
from src.sonic.trance_presets import get_trance_profile

def generate_pure_preview():
    print("\n" + "=" * 60)
    print("💎 GENERATING GENOME_PURE PREVIEW (15 seconds)")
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
    
    # HPF 100Hz (remove mud)
    sos_hpf = signal.butter(4, 100, 'hp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_hpf, voice_audio)
    
    # Boost 3kHz (presence/clarity) - Parametric EQ simulation
    # Using a peaking filter
    from scipy.signal import iirpeak
    b, a = iirpeak(3000 / (SAMPLE_RATE/2), Q=2)
    voice_audio = signal.lfilter(b, a, voice_audio) * 1.4  # +3dB boost
    
    # LPF 8kHz (remove harshness)
    sos_lpf = signal.butter(2, 8000, 'lp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_lpf, voice_audio)
    
    print("   ✅ HPF 100Hz + Boost 3kHz + LPF 8kHz applied")
    
    # 3. Generate PURE Binaural (NO PINK NOISE)
    print("\n🌌 Generating PURE Binaural (963Hz + Schumann)...")
    
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    # Pure 963Hz carrier with 7.83Hz binaural beat
    carrier_hz = 963.0
    beat_hz = 7.83  # Schumann resonance
    
    freq_l = carrier_hz - (beat_hz / 2)
    freq_r = carrier_hz + (beat_hz / 2)
    
    # Pure sine waves (NO NOISE)
    tone_l = np.sin(2 * np.pi * freq_l * t) * 0.15  # -16dB
    tone_r = np.sin(2 * np.pi * freq_r * t) * 0.15
    
    # Sub-bass anchor (45Hz) - very subtle
    sub_bass = np.sin(2 * np.pi * 45.0 * t) * 0.08  # -22dB
    
    # Combine to stereo
    binaural_l = tone_l + sub_bass
    binaural_r = tone_r + sub_bass
    
    binaural_stereo = np.column_stack((binaural_l, binaural_r))
    
    print(f"   Carrier: {carrier_hz}Hz")
    print(f"   Beat: {beat_hz}Hz (Schumann)")
    print(f"   Mode: PURE (no pink noise)")
    
    # 4. Prepare voice for mixing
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
    
    # 5. AGGRESSIVE SIDECHAIN (Ducking)
    print("\n🎚️  Applying Aggressive Sidechain Ducking...")
    
    # Voice envelope detection
    voice_mono = np.mean(np.abs(voice_stereo), axis=1)
    
    # Smooth envelope (fast attack, slow release)
    sos_env = signal.butter(1, 10, 'lp', fs=SAMPLE_RATE, output='sos')
    envelope = signal.sosfilt(sos_env, voice_mono)
    envelope = np.clip(envelope * 8.0, 0, 1.0)  # High sensitivity
    
    # Ducking curve: When voice active, binaural drops to 20%
    # When voice silent, binaural at 100%
    ducking = 1.0 - (envelope * 0.8)  # Max 80% reduction
    ducking = np.clip(ducking, 0.2, 1.0)
    
    # Apply ducking to binaural
    binaural_stereo[:, 0] *= ducking
    binaural_stereo[:, 1] *= ducking
    
    print("   ✅ Ducking: -14dB when voice active")
    
    # 6. Final Mix
    print("\n🎛️  Final Mix...")
    
    # Voice at 0dB, binaural at -6dB base
    final_mix = (voice_stereo * 0.9) + (binaural_stereo * 0.5)
    
    # Normalize to -1dB peak
    max_val = np.max(np.abs(final_mix))
    target_peak = 0.89  # -1dB
    if max_val > target_peak:
        final_mix = final_mix * (target_peak / max_val)
    
    # 7. Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/preview_pure_{timestamp}.wav"
    
    sf.write(output_path, final_mix, SAMPLE_RATE, subtype='PCM_24')
    
    print(f"\n💾 PREVIEW SAVED: {output_path}")
    print("=" * 60)
    print("📊 SPECS:")
    print(f"   Duration: {DURATION}s")
    print(f"   Carrier: 963Hz PURE")
    print(f"   Beat: 7.83Hz Schumann")
    print(f"   Noise: NONE (black silence)")
    print(f"   Ducking: AGGRESSIVE (-14dB)")
    print(f"   Voice EQ: HPF 100Hz + Presence 3kHz")
    print("=" * 60)
    
    return output_path

if __name__ == "__main__":
    generate_pure_preview()
