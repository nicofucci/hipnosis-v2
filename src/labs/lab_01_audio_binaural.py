import numpy as np
import scipy.io.wavfile as wavfile
from scipy.fft import fft, fftfreq
import os

# --- CONFIGURATION (Standards v1.1.1) ---
SAMPLE_RATE = 48000
DURATION_SEC = 5
CARRIER_FREQ = 200.0  # Hz
TARGET_BEAT = 6.0     # Hz (Theta)
OUTPUT_DIR = "storage/sessions"
FILENAME = "lab_01_binaural_check.wav"

def generate_sine_wave(freq, duration, sample_rate):
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    # Generate pure sine wave at 32-bit float precision first
    waveform = np.sin(2 * np.pi * freq * t).astype(np.float32)
    return waveform

def verify_audio_fft(audio_data, sample_rate, target_freqs):
    """
    Verifies if the peak frequencies in the audio data match the target frequencies.
    """
    N = len(audio_data)
    yf = fft(audio_data)
    xf = fftfreq(N, 1 / sample_rate)
    
    # Get positive frequencies only
    idx = np.where(xf > 0)
    freqs = xf[idx]
    mags = np.abs(yf[idx])
    
    # Find peak frequency
    peak_idx = np.argmax(mags)
    peak_freq = freqs[peak_idx]
    
    print(f"  -> Audio Channel Analysis: Peak Frequency detected at {peak_freq:.2f} Hz")
    
    # Check against targets (allow small tolerance)
    match = False
    for target in target_freqs:
        if abs(peak_freq - target) < 1.0:
            match = True
            print(f"     [PASS] Matches target {target} Hz")
    
    if not match:
        print(f"     [FAIL] Did not match any target frequencies {target_freqs}")
        return False
    return True

def run_lab():
    print("🧪 LAB 01: BINAURAL AUDIO GENERATION & QA")
    print("=========================================")
    
    # 1. Frequency Calculation
    freq_left = CARRIER_FREQ
    freq_right = CARRIER_FREQ + TARGET_BEAT
    print(f"⚙️  Params: Left={freq_left}Hz, Right={freq_right}Hz, Beat={TARGET_BEAT}Hz")
    print(f"⚙️  Standard: {SAMPLE_RATE}Hz / 32-bit Float Processing")

    # 2. Generation (Float32)
    wave_left = generate_sine_wave(freq_left, DURATION_SEC, SAMPLE_RATE)
    wave_right = generate_sine_wave(freq_right, DURATION_SEC, SAMPLE_RATE)
    
    # 3. Attenuation (Safety: -20dB = 0.1 amplitude approx)
    # Using 0.5 for audibility in lab, usually lower for background
    wave_left *= 0.5
    wave_right *= 0.5
    
    # 4. Interleaving for Stereo output
    stereo_wave = np.column_stack((wave_left, wave_right))
    
    # 5. QA: FFT Validation BEFORE saving
    print("\n🔍 QA CHECK: Performing Fast Fourier Transform (FFT)...")
    valid_l = verify_audio_fft(wave_left, SAMPLE_RATE, [freq_left])
    valid_r = verify_audio_fft(wave_right, SAMPLE_RATE, [freq_right])
    
    if not (valid_l and valid_r):
        print("\n❌ CRITICAL: Frequency validation failed. Aborting write.")
        return

    # 6. Mastering to 24-bit PCM (Architecture Requirement)
    # Normalize to range before converting
    stereo_wave_int = (stereo_wave * 2147483647).astype(np.int32)
    # Note: scipywav doesn't natively support 24-bit int writing easily without heavy lifting or using soundfile.
    # We will use soundfile for 24-bit support as per requirements.txt
    
    try:
        import soundfile as sf
        outfile = os.path.join(OUTPUT_DIR, FILENAME)
        sf.write(outfile, stereo_wave, SAMPLE_RATE, subtype='PCM_24')
        print(f"\n✅ SUCCESS: Audio rendered to {outfile}")
        print("   Format: 48kHz / 24-bit PCM / Stereo")
    except ImportError:
        print("\n⚠️  WARNING: 'soundfile' library not found. Falling back to Scipy 16-bit WAV.")
        outfile = os.path.join(OUTPUT_DIR, "lab_01_fallback_16bit.wav")
        wavfile.write(outfile, SAMPLE_RATE, stereo_wave.astype(np.float32))
        print(f"   Saved to {outfile}")

if __name__ == "__main__":
    run_lab()
