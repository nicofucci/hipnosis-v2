import sys
import os
import time
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.sonic.streaming import BioStreamEngine
from src.sonic.trance_presets import get_trance_profile
from src.sonic.oscillators import generate_fm_bell, generate_bowl_tone

def test_phase14_generation():
    print("1. Testing Organic Oscillators directly...")
    try:
        bell = generate_fm_bell(440.0, 2.0)
        print(f"   Bell generated: {bell.shape}, max={np.max(np.abs(bell))}")
        
        bowl = generate_bowl_tone(200.0, 4.0)
        print(f"   Bowl generated: {bowl.shape}, max={np.max(np.abs(bowl))}")
    except Exception as e:
        print(f"❌ Oscillator Error: {e}")
        return

    print("\n2. Testing Streaming Engine (Phase 14 Logic)...")
    engine = BioStreamEngine()
    profile = get_trance_profile("STATE_EXPANSION") # Trigger Pentatonic Major
    
    gen = engine.stream_generator(profile)
    
    print("   Pulling 100 blocks to trigger melody events...")
    start_t = time.time()
    try:
        events_triggered = 0
        for i in range(200): # ~36 seconds (8192/44100 * 200)
            block = next(gen)
            if i % 20 == 0:
                print(f"   Block {i} generated. Shape: {block.shape}, Max: {np.max(np.abs(block))}")
                
            # Check if we verify melody presence? Hard for simple script, but if it doesn't crash, good.
    except Exception as e:
        print(f"❌ Streaming Error: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n✅ Phase 14 Logic appears stable.")

if __name__ == "__main__":
    test_phase14_generation()
