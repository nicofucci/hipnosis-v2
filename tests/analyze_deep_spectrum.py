#!/usr/bin/env python3
"""
DEEP SPECTRAL ANALYZER
Performs forensic audio analysis on generated tracks.
Targeting: 639Hz (Telepathy) and 40Hz (Gamma).
"""

import sys
import os
import numpy as np
import librosa
import scipy.signal as signal
from scipy.signal import welch

def analyze_deep(audio_path, target_freq=639.0):
    print("="*60)
    print(f"🕵️  DEEP SPECTRAL FORENSICS: {os.path.basename(audio_path)}")
    print("="*60)
    
    # 1. Load Audio
    print(f"📂 Loading audio...")
    y, sr = librosa.load(audio_path, sr=None, mono=False)
    
    if y.ndim == 2:
        y_mono = np.mean(y, axis=0)
    else:
        y_mono = y
        
    duration = len(y_mono) / sr
    print(f"   Duration: {duration:.2f}s")
    print(f"   Sample Rate: {sr}Hz")
    
    # 2. Power Spectral Density (Welch)
    print(f"\n📊 Computing PSD (Welch Method)...")
    # High resolution FFT
    nperseg = sr * 2 # 0.5 Hz resolution
    f, Pxx = welch(y_mono, fs=sr, nperseg=nperseg)
    
    # 3. Analyze Target Frequency (639Hz)
    print(f"\n🎯 TARGET FREQUENCY ANALYSIS ({target_freq}Hz):")
    idx_target = np.argmin(np.abs(f - target_freq))
    power_target = Pxx[idx_target]
    db_target = 10 * np.log10(power_target + 1e-15)
    
    print(f"   Peak Power at {f[idx_target]:.2f}Hz: {db_target:.2f} dB/Hz")
    
    # 4. Analyze Noise Floor (surrounding region)
    # Exclude target +/- 5Hz
    mask = np.ones_like(f, dtype=bool)
    mask[max(0, idx_target-10):min(len(f), idx_target+11)] = False
    
    # We define "Noise" here as the ambient texture. 
    # Valid range 100Hz - 2000Hz (Mid band) excluding target
    mask_mid = (f > 200) & (f < 2000) & mask
    
    noise_floor_mid = np.mean(Pxx[mask_mid])
    db_noise = 10 * np.log10(noise_floor_mid + 1e-15)
    
    snr = db_target - db_noise
    print(f"   Ambient Noise Floor (Mid): {db_noise:.2f} dB/Hz")
    print(f"   Prominence (SNR): {snr:.2f} dB")
    
    if snr > 20:
        print("   ✅ VERDICT: Dominant Signal (Sacred Frequency is clear)")
    elif snr > 10:
        print("   ⚠️ VERDICT: Balanced Mix (Frequency blends with texture)")
    else:
        print("   ❌ VERDICT: Masked Signal (Hard to distinguish)")

    # 5. Analyze Gamma Link (40Hz)
    print(f"\n⚡ GAMMA CARRIER ANALYSIS (40Hz):")
    target_gamma = 40.0
    idx_gamma = np.argmin(np.abs(f - target_gamma))
    power_gamma = Pxx[idx_gamma]
    db_gamma = 10 * np.log10(power_gamma + 1e-15)
    
    print(f"   Gamma Power at {f[idx_gamma]:.2f}Hz: {db_gamma:.2f} dB/Hz")
    
    # 6. Harmonic Distortion (2nd, 3rd harmonics of 639Hz)
    print(f"\n📉 HARMONIC PURITY:")
    h2 = target_freq * 2
    h3 = target_freq * 3
    
    idx_h2 = np.argmin(np.abs(f - h2))
    idx_h3 = np.argmin(np.abs(f - h3))
    
    db_h2 = 10 * np.log10(Pxx[idx_h2] + 1e-15)
    db_h3 = 10 * np.log10(Pxx[idx_h3] + 1e-15)
    
    print(f"   2nd Harmonic ({h2:.0f}Hz): {db_h2:.2f} dB (Relative: {db_h2 - db_target:.2f} dB)")
    print(f"   3rd Harmonic ({h3:.0f}Hz): {db_h3:.2f} dB (Relative: {db_h3 - db_target:.2f} dB)")
    
    print("\n✅ Deep Analysis Complete")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze_deep_spectrum.py <wav_file>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    target_freq = float(sys.argv[2]) if len(sys.argv) > 2 else 639.0
    analyze_deep(file_path, target_freq=target_freq)
