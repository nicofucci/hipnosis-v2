import asyncio
import os
import sys
import logging

# Mock logging and os for standalone test or import if path correct
sys.path.append(os.getcwd())
from src.decon_app.main import prepare_cloning_sample

logging.basicConfig(level=logging.INFO)

async def test_optimization():
    # 1. Create a dummy large-ish wav file (not 376MB, just enough to test trimming)
    test_wav = "storage/temp_uploads/test_large.wav"
    os.makedirs("storage/temp_uploads", exist_ok=True)
    
    print("Generating test dummy audio (5 seconds)...")
    # Generate 5s of noise
    os.system(f"ffmpeg -y -f lavfi -i \"sine=frequency=440:duration=5\" {test_wav}")
    
    if not os.path.exists(test_wav):
        print("Failed to generate test wav")
        return

    print(f"Original size: {os.path.getsize(test_wav)} bytes")
    
    # 2. Run optimization
    opt_path = await prepare_cloning_sample(test_wav)
    
    print(f"Optimized path: {opt_path}")
    if os.path.exists(opt_path):
        print(f"Optimized size: {os.path.getsize(opt_path)} bytes")
        # Check duration
        duration = os.popen(f"ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 {opt_path}").read().strip()
        print(f"Optimized duration: {duration}s")
        
        # Cleanup
        # os.remove(test_wav)
        # os.remove(opt_path)
    else:
        print("Optimization failed to produce output")

if __name__ == "__main__":
    asyncio.run(test_optimization())
