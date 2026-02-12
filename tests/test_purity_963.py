#!/usr/bin/env python3
"""
Test de Pureza Espectral: 963Hz
Verifica que la generación de la "Frecuencia de Dios" sea matemáticamente perfecta
y libre de aliasing o distorsión armónica.
"""

import sys
import os
import numpy as np
import soundfile as sf
from scipy.signal import welch

# Add project root to path
sys.path.append(os.getcwd())

from src.sonic.oscillators import generate_sine_wave

def analyze_purity(freq=963.0, duration=10.0, sample_rate=48000):
    print("="*60)
    print(f"🔬 SPECTRAL PURITY TEST: {freq}Hz")
    print("="*60)
    
    # 1. Generate Tone
    print(f"Generating {duration}s of {freq}Hz pure sine...")
    audio = generate_sine_wave(freq, duration, sample_rate)
    
    # 2. Analyze
    # Usamos Welch's method para estimar la densidad espectral de potencia (PSD)
    f, Pxx = welch(audio, fs=sample_rate, nperseg=sample_rate) # 1Hz resolution
    
    # Find Peak
    peak_idx = np.argmax(Pxx)
    peak_freq = f[peak_idx]
    peak_power = Pxx[peak_idx]
    
    print(f"\n📊 ANALYSIS RESULTS:")
    print(f"   Peak Frequency: {peak_freq:.2f} Hz (Target: {freq} Hz)")
    print(f"   Peak Power: {10 * np.log10(peak_power):.2f} dB/Hz")
    
    # Check Harmonics (2nd, 3rd)
    h2_freq = freq * 2
    h3_freq = freq * 3
    
    # Find closest indices
    idx_h2 = np.argmin(np.abs(f - h2_freq))
    idx_h3 = np.argmin(np.abs(f - h3_freq))
    
    p_h2 = Pxx[idx_h2]
    p_h3 = Pxx[idx_h3]
    
    db_h2 = 10 * np.log10(p_h2)
    db_h3 = 10 * np.log10(p_h3)
    
    relative_h2 = db_h2 - (10 * np.log10(peak_power))
    relative_h3 = db_h3 - (10 * np.log10(peak_power))
    
    print(f"\n📉 HARMONIC DISTORTION:")
    print(f"   2nd Harmonic ({h2_freq:.0f}Hz): {db_h2:.2f} dB (Relative: {relative_h2:.2f} dB)")
    print(f"   3rd Harmonic ({h3_freq:.0f}Hz): {db_h3:.2f} dB (Relative: {relative_h3:.2f} dB)")
    
    # Noise Floor (Avg of non-harmonic frequencies)
    # Mask out peak and harmonics
    mask = np.ones_like(Pxx, dtype=bool)
    mask[max(0, peak_idx-5):min(len(mask), peak_idx+6)] = False
    mask[max(0, idx_h2-5):min(len(mask), idx_h2+6)] = False
    mask[max(0, idx_h3-5):min(len(mask), idx_h3+6)] = False
    
    noise_floor = np.mean(Pxx[mask])
    noise_db = 10 * np.log10(noise_floor)
    snr = 10 * np.log10(peak_power / noise_floor)
    
    print(f"\n🔇 SIGNAL-TO-NOISE RATIO:")
    print(f"   Noise Floor: {noise_db:.2f} dB")
    print(f"   SNR: {snr:.2f} dB")
    
    # Verdict
    is_pure = abs(peak_freq - freq) < 1.0 and relative_h2 < -60 and snr > 80
    
    print(f"\n🎯 VERDICT:")
    if is_pure:
        print("   ✅ SPECTRAL PURITY CONFIRMED")
    else:
        print("   ⚠️ IMPURITIES DETECTED")
        
    # Save file for inspection
    output_path = f"storage/test_purity_{int(freq)}Hz.wav"
    sf.write(output_path, audio, sample_rate)
    print(f"\n💾 Saved reference file: {output_path}")

if __name__ == "__main__":
    analyze_purity(963.0)
