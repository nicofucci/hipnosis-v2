"""
REALITY ENGINE - OFFLINE RENDERER
Generates high-quality audio files (WAV) faster than real-time.
Adapts the streaming engine for batch processing.
"""
import numpy as np
import scipy.io.wavfile as wavfile
import io
import time
from typing import Optional

from src.sonic.trance_presets import TranceProfile
from src.sonic.streaming import BioStreamEngine

class OfflineRenderer:
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        # Larger block size for offline efficiency
        self.engine = BioStreamEngine(sample_rate=sample_rate, block_size=16384)
        
    def render_session(self, profile: TranceProfile, duration_min: int) -> io.BytesIO:
        """
        Generates a WAV file in-memory for the given profile and duration.
        Returns a BytesIO object containing the WAV data.
        """
        total_samples = int(duration_min * 60 * self.sample_rate)
        # We process in chunks using the generator
        
        frames = []
        samples_generated = 0
        
        # Generator initialization
        # We don't use biofeedback for offline tracks (static state for consistency)
        stream_gen = self.engine.stream_generator(profile)
        
        print(f"Rendering {duration_min} min track for {profile.name}...")
        
        while samples_generated < total_samples:
            block = next(stream_gen)
            
            # Truncate if over total
            remaining = total_samples - samples_generated
            if len(block) > remaining:
                block = block[:remaining]
                
            frames.append(block)
            samples_generated += len(block)
            
        # Concatenate all blocks
        full_audio = np.concatenate(frames, axis=0)
        
        # Normalize/Mastering pass (ensure -1.0 to 1.0)
        max_peak = np.max(np.abs(full_audio))
        if max_peak > 0.99:
            full_audio = full_audio * (0.95 / max_peak)
            
        # Convert to 16-bit PCM
        int16_audio = (full_audio * 32767).astype(np.int16)
        
        # Write to BytesIO
        buffer = io.BytesIO()
        wavfile.write(buffer, self.sample_rate, int16_audio)
        buffer.seek(0)
        
        print(f"Render complete. Size: {len(buffer.getbuffer()) / 1024 / 1024:.2f} MB")
        return buffer

    def session_generator(self, profile: TranceProfile, duration_min: int):
        """
        Yields raw PCM (int16 bytes) chunks for the session.
        Useful for streaming directly to a pipe/encoder.
        """
        total_samples = int(duration_min * 60 * self.sample_rate)
        samples_generated = 0
        
        # We don't use biofeedback for offline tracks
        stream_gen = self.engine.stream_generator(profile)
        
        while samples_generated < total_samples:
            block = next(stream_gen)
            
            # Truncate
            remaining = total_samples - samples_generated
            if len(block) > remaining:
                block = block[:remaining]
            
            # Normalize check (simple clip)
            # Efficient block-level clipping
            block = np.clip(block, -1.0, 1.0)
            
            # Convert to int16 bytes
            audio_int16 = (block * 32767).astype(np.int16)
            yield audio_int16.tobytes()
            
            samples_generated += len(block)
