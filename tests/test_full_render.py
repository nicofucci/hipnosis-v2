import sys
import os
import asyncio
import io

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.sonic.trance_presets import get_trance_profile
from src.sonic.renderer import OfflineRenderer

async def test_full_flow():
    print("1. Initializing Renderer...")
    try:
        renderer = OfflineRenderer()
        profile = get_trance_profile("STATE_FOCUS")
    except Exception as e:
        print(f"Error initializing: {e}")
        return

    print("2. Rendering 1 minute of audio (CPU bound)...")
    # Simulate run_in_executor
    loop = asyncio.get_event_loop()
    
    def render_task():
        return renderer.render_session(profile, 1) # 1 minute
        
    wav_buffer = await loop.run_in_executor(None, render_task)
    wav_size = wav_buffer.getbuffer().nbytes
    print(f"   WAV generated. Size: {wav_size} bytes")
    
    wav_buffer.seek(0)
    
    print("3. Converting to MP3 via ffmpeg pipe...")
    try:
        process = await asyncio.create_subprocess_exec(
            "ffmpeg", 
            "-f", "wav", "-i", "pipe:0",
            "-y",
            "-f", "mp3",
            "-ab", "192k",
            "pipe:1",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        mp3_data, stderr_data = await process.communicate(input=wav_buffer.read())
        
        if process.returncode != 0:
            print(f"FFmpeg Error: {stderr_data.decode()}")
        else:
            print(f"Success! MP3 generated. Size: {len(mp3_data)} bytes")
            
    except Exception as e:
        print(f"Conversion Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_full_flow())
