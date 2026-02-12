"""
REALITY ENGINE - MAIN STREAM SIMULATION
Simula una sesión en vivo de 30 segundos, inyectando biofeedback simulado
y guardando el resultado como 'stream_dump.wav'.
"""

import numpy as np
import scipy.io.wavfile as wav
import time
import logging
from src.sonic.streaming import BioStreamEngine
from src.sonic.trance_presets import get_trance_profile

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("MainStream")

def main():
    profile = get_trance_profile("FLUIR") # Expansion State
    engine = BioStreamEngine(sample_rate=44100, block_size=4096)
    
    logger.info(f"🎧 Starting Stream: {profile.name}...")
    
    # Mock Hardware Input
    def mock_bio_sensor():
        # Simulate user behavior over time
        t = time.time() % 30 # Loop every 30s
        if t < 10: return 60.0 # Baseline state
        if t < 20: return 25.0 # STRESS EVENT! (HRV drops) -> System should adapt
        return 80.0 # Deep Relax -> System should deepen
        
    stream_gen = engine.stream_generator(profile, bio_callback=mock_bio_sensor)
    
    # Run for ~10 seconds
    blocks = []
    max_blocks = 100 # Approx 9 seconds
    
    try:
        for i, block in enumerate(stream_gen):
            blocks.append(block)
            if i % 10 == 0:
                print(f"   ...streaming block {i}/{max_blocks}")
            if i >= max_blocks:
                break
    except KeyboardInterrupt:
        pass
        
    # Concatenate and Save
    full_audio = np.concatenate(blocks)
    filename = "stream_dump.wav"
    wav.write(filename, 44100, (full_audio * 32767).astype(np.int16))
    
    logger.info(f"💾 Stream dumped to {filename}")
    logger.info("✅ Phase Continuity Verification: Listen for clicks at block boundaries.")
    logger.info("✅ Adaptation Verification: Listen for changes around t=3s (Stress) and t=6s (Relax).")

if __name__ == "__main__":
    main()
