import soundfile as sf
import numpy as np
import librosa
import matplotlib.pyplot as plt

FILE_PATH = "/home/leoslo/Scaricati/Act_Gland_Pineal_GAMMA_50Hz_V3_POWER.wav"

def analyze_audio(path):
    print(f"Analyzing: {path}")
    y, sr = sf.read(path)
    if y.ndim > 1:
        y = np.mean(y, axis=1)
    
    # amplitude stats
    peak = np.max(np.abs(y))
    rms = np.sqrt(np.mean(y**2))
    print(f"Peak: {peak:.4f} ({20*np.log10(peak):.2f} dB)")
    print(f"RMS: {rms:.4f} ({20*np.log10(rms):.2f} dB)")
    print(f"Crest Factor: {20*np.log10(peak/rms):.2f} dB")
    
    # frequency analysis
    S = np.abs(librosa.stft(y))
    freqs = librosa.fft_frequencies(sr=sr)
    mean_spec = np.mean(S, axis=1)
    
    # Energy in bands
    bands = {
        "Sub-Bass (0-60Hz)": (0, 60),
        "Bass (60-250Hz)": (60, 250),
        "Mid (250-2000Hz)": (250, 2000),
        "High (2000-8000Hz)": (2000, 8000),
        "Very High (>8000Hz)": (8000, sr//2)
    }
    
    total_energy = np.sum(mean_spec)
    print("\nSpectral Energy Distribution:")
    for name, (low, high) in bands.items():
        mask = (freqs >= low) & (freqs < high)
        band_energy = np.sum(mean_spec[mask])
        print(f"{name}: {100*band_energy/total_energy:.1f}%")

    # Check specifically for Solfeggio/Carrier frequencies
    target_freqs = [50, 432, 852, 888, 963] # Gamma, Carrier, Solfeggio
    print("\nTarget Frequency Magnitudes (Relative Strength):")
    for f in target_freqs:
        idx = np.argmin(np.abs(freqs - f))
        mag = mean_spec[idx]
        print(f"{f} Hz: {mag:.4f}")

if __name__ == "__main__":
    analyze_audio(FILE_PATH)
