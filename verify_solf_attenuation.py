import numpy as np
from src.deconstructor.binaural_injector import generate_solfeggio_layer

def db(amplitude):
    return 20 * np.log10(np.max(np.abs(amplitude)) + 1e-10)

print("Checking Solfeggio Attenuation (Target: High freqs should be quieter)")
freqs = [174, 396, 528, 852, 963]

for f in freqs:
    # Generate 1 sec at -24dB
    tone = generate_solfeggio_layer(freq=f, duration_sec=1.0, volume_db=-24, warmth=0.15)
    peak_db = db(tone)
    print(f"{f} Hz: Peak {peak_db:.2f} dB")

print("\nExpected:")
print("174/396 Hz: ~ -24.0 dB")
print("528 Hz: ~ -27.0 dB (-3dB atten)")
print("852/963 Hz: ~ -29.0 dB (-5dB atten)")
