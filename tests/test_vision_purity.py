#!/usr/bin/env python3
"""
Test de Pureza en Mezcla Completa: STATE_VISION (963Hz)
Verifica la relación Señal/Ruido del tono portador dentro de la mezcla completa.
"""

import sys
import os
import numpy as np
import soundfile as sf
import scipy.signal as signal
from datetime import datetime

# Add project root to path
sys.path.append(os.getcwd())

from src.sonic.trance_engine import TranceGenerator
from src.sonic.trance_presets import get_trance_profile

def test_vision_mix_purity():
    print("="*60)
    print("🔬 FULL MIX PURITY TEST: STATE_VISION (963Hz)")
    print("="*60)
    
    # 1. Setup
    duration = 30.0 # 30 seconds
    sr = 48000
    engine = TranceGenerator(sample_rate=sr)
    profile = get_trance_profile("STATE_VISION")
    
    print(f"Profile: {profile.name}")
    print(f"Carrier: {profile.carrier_hz} Hz")
    print(f"Beat: {profile.beat_hz} Hz")
    
    # 2. Generate
    print(f"\nGenerando {duration}s de mezcla completa...")
    audio = engine.generate_trance_session(profile, duration_sec=duration)
    
    # 3. Analyze 963Hz Dominance
    # Convert to Mono
    if audio.ndim == 2:
        audio_mono = np.mean(audio, axis=1)
    else:
        audio_mono = audio
        
    # Welch PSD
    f, Pxx = signal.welch(audio_mono, fs=sr, nperseg=sr)
    
    # Find 963Hz Power
    target_freq = 963.0
    idx_target = np.argmin(np.abs(f - target_freq))
    power_target = Pxx[idx_target]
    db_target = 10 * np.log10(power_target)
    
    print(f"\n📊 SPECTRAL ANALYSIS:")
    print(f"   Carrier Power ({target_freq}Hz): {db_target:.2f} dB/Hz")
    
    # Calculate Noise Floor (avg power excluding target +- 10Hz)
    mask = np.ones_like(f, dtype=bool)
    mask[max(0, idx_target-10):min(len(f), idx_target+11)] = False
    
    # Also exclude Sub-Bass and harmonics
    # Roughly exclude < 200Hz (Bass/Pads) to check MID range purity
    mask[f < 200] = False
    
    noise_floor_power = np.mean(Pxx[mask])
    db_noise = 10 * np.log10(noise_floor_power)
    
    snr = db_target - db_noise
    
    print(f"   Background Level (Mid-High): {db_noise:.2f} dB/Hz")
    print(f"   Effective Prominence (SNR): {snr:.2f} dB")
    
    # Verdicts
    # Ideally > 20dB prominence for a "Pure" feel, > 10dB for a "Pad" feel
    print(f"\n🎯 VERDICT:")
    if snr > 20.0:
        print("   ✅ HIGH PURITY (Tone clearly dominant)")
    elif snr > 10.0:
        print("   ⚠️ MEDIUM PURITY (Tone blends with texture)")
    else:
        print("   ❌ LOW PURITY (Tone masked by texture)")
        
    # Save
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/test_vision_mix_{timestamp}.wav"
    sf.write(output_path, audio, sr)
    print(f"\n💾 Saved file: {output_path}")

if __name__ == "__main__":
    test_vision_mix_purity()
