
import os
import sys
import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as signal

def deep_audit(filename):
    print(f"🔬 DEEP AUDIT: {filename}")
    
    if not os.path.exists(filename):
        print("❌ File not found.")
        return
        
    sr, data = wav.read(filename)
    
    # Duration
    duration = len(data) / sr
    print(f"⏱️ Duration: {duration:.2f}s")
    
    # Mono conversion for analysis
    if data.ndim == 2:
        # Use Left channel (usually carrier)
        sig = data[:, 0]
    else:
        sig = data
        
    # Analyze middle segment (stable state)
    # Minute 15 to 16
    start_samp = 15 * 60 * sr
    end_samp = 16 * 60 * sr
    chunk = sig[start_samp:end_samp]
    
    if len(chunk) == 0:
        print("⚠️ Audio too short for mid-session analysis. Using start.")
        chunk = sig[0:sr*60]
    
    # PSD (Welch)
    freqs, psd = signal.welch(chunk, sr, nperseg=sr*4) # High freq resolution (0.25Hz)
    
    # 1. Check 348Hz (The Artifact)
    # Find index closest to 348
    idx_348 = np.argmin(np.abs(freqs - 348.0))
    pwr_348 = psd[idx_348]
    
    # 2. Check 963Hz (The Target)
    idx_963 = np.argmin(np.abs(freqs - 963.0))
    pwr_963 = psd[idx_963]
    
    # 3. Check Sub-bass (e.g. 45 or 90 Hz)
    idx_sub = np.argmin(np.abs(freqs - 45.0)) # 45Hz sub
    pwr_sub = psd[idx_sub]
    
    # Normalize to dB 
    # Use max peak as 0dB ref
    ref_vals = [pwr_348, pwr_963, pwr_sub]
    max_pwr = np.max(psd)
    
    def to_db(val, ref):
        if val == 0: return -100
        return 10 * np.log10(val / ref)
        
    db_348 = to_db(pwr_348, max_pwr)
    db_963 = to_db(pwr_963, max_pwr)
    db_sub = to_db(pwr_sub, max_pwr)
    
    print("-" * 40)
    print("📊 SPECTRAL REPORT (Relative to Peak)")
    print(f"   🔴 348Hz (Artifact): {db_348:.2f} dB")
    print(f"   🟢 963Hz (Pineal):   {db_963:.2f} dB")
    print(f"   🟣 Sub-Bass (~45Hz): {db_sub:.2f} dB")
    
    # Validation logic
    # Artifact should be significantly lower than Target
    diff = db_963 - db_348
    print("-" * 40)
    
    if db_348 < -40.0:
        print("✅ PASS: 348Hz is effectively silent (floor noise).")
    elif diff > 10.0:
        print(f"✅ PASS: 348Hz is {diff:.1f}dB quieter than 963Hz.")
    else:
        print(f"⚠️ FAIL: 348Hz is still present ({db_348}dB) and close to target.")

    # Check Peaks
    top_indices = np.argsort(psd)[-5:][::-1]
    print("🏔️ TOP 5 FREQUENCIES:")
    for i in top_indices:
        print(f"   {freqs[i]:.2f} Hz ({to_db(psd[i], max_pwr):.2f} dB)")

if __name__ == "__main__":
    deep_audit("storage/audit_v3_nico.wav")
