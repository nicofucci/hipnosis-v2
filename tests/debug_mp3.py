import asyncio
import io
import wave
import struct
import math

async def test_conversion():
    print("Generating dummy WAV...")
    # Generate 1 second of audio
    sample_rate = 44100
    duration = 1.0
    num_samples = int(sample_rate * duration)
    
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        
        data = []
        for i in range(num_samples):
            value = int(32767.0 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            data.append(struct.pack('<h', value))
        wav_file.writeframes(b''.join(data))
    
    wav_buffer.seek(0)
    wav_bytes = wav_buffer.read()
    print(f"WAV size: {len(wav_bytes)} bytes")
    
    print("Starting ffmpeg process...")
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
        
        print("Commencing communication...")
        stdout_data, stderr_data = await process.communicate(input=wav_bytes)
        
        print(f"Return Code: {process.returncode}")
        if process.returncode != 0:
            print(f"Error: {stderr_data.decode()}")
        else:
            print(f"Success! MP3 size: {len(stdout_data)} bytes")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_conversion())
