import sys
import logging
import os

# Set up logging
logging.basicConfig(level=logging.INFO)

# Add src to path
sys.path.append(os.getcwd())

from src.deconstructor.binaural_injector import full_optimize

INPUT_PATH = "/home/leoslo/Hipnosis/storage/deconstructor/manual_pineal_gamma/input/original.wav"
OUTPUT_PATH = "/home/leoslo/Scaricati/Act_Gland_Pineal_GAMMA_50Hz_V3_POWER.wav"

def run():
    print(f"Starting High-Power Optimization for: {INPUT_PATH}")
    
    result = full_optimize(
        audio_path=INPUT_PATH,
        output_path=OUTPUT_PATH,
        binaural_preset="peak_awareness",  # Gamma 50Hz
        binaural_volume_db=-15,           # Boosted volume (normally -18)
        solfeggio_freqs=[852, 963, 888],  # Requested freqs
        solfeggio_volume_db=-20,          # Boosted volume (normally -24)
        center_voice=True
    )
    
    print("\nOptimization Complete!")
    print(f"Saved to: {OUTPUT_PATH}")
    print(f"Steps: {result['steps']}")
    print(f"Duration: {result['duration_sec']}s")

if __name__ == "__main__":
    run()
