#!/usr/bin/env python3
"""
COMFORT AUDIO PREVIEW (15 seconds)
Tests: Reduced brightness, melodic layer, voice balance
"""

import sys
import os
import time
import numpy as np
import soundfile as sf
from datetime import datetime

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer
from src.sonic.trance_engine import TranceGenerator
from src.sonic.trance_presets import get_trance_profile

def generate_comfort_preview():
    print("\n" + "=" * 60)
    print("🎧 GENERATING COMFORT PREVIEW (15 seconds)")
    print("=" * 60)
    
    # Config
    DURATION = 15.0
    SAMPLE_RATE = 48000
    PROFILE_KEY = "STATE_VISION_COMFORT"
    
    # Short test script
    script_text = """
    Nico, respira profundamente.
    Siente la calma entrando en tu cuerpo.
    """
    
    # Initialize
    renderer = AudioRenderer(sample_rate=SAMPLE_RATE)
    trance_engine = TranceGenerator(sample_rate=SAMPLE_RATE)
    
    # 1. Generate Voice (short, no time-stretch needed)
    print("\n🎤 Generating Voice...")
    voice_audio = renderer._generate_cloud_voice(
        script_text, 
        voice_id="TxGEqnHWrfWFTfGW9XjX"
    )
    
    voice_dur = len(voice_audio) / SAMPLE_RATE
    print(f"   Voice: {voice_dur:.2f}s")
    
    # 2. Generate Trance (COMFORT profile)
    print("\n🎵 Generating Trance (COMFORT Edition)...")
    profile = get_trance_profile(PROFILE_KEY)
    
    print(f"   Profile: {profile.name}")
    print(f"   Genome: brightness={profile.genome.brightness}, density={profile.genome.density}")
    
    trance_audio = trance_engine.generate_trance_session(profile, DURATION)
    
    # 3. Add Simple Melodic Layer (Pentatonic Arpeggio)
    print("\n🎹 Adding Melodic Layer (Pentatonic)...")
    
    # C Pentatonic: C4, D4, E4, G4, A4 (261.6, 293.7, 329.6, 392.0, 440.0)
    pentatonic = [261.6, 293.7, 329.6, 392.0, 440.0]
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    melody = np.zeros_like(t)
    note_dur = 2.0  # Each note 2 seconds
    
    for i, freq in enumerate(pentatonic[:int(DURATION/note_dur)]):
        start_sample = int(i * note_dur * SAMPLE_RATE)
        end_sample = int((i + 1) * note_dur * SAMPLE_RATE)
        
        if end_sample > len(t):
            end_sample = len(t)
        
        note_t = t[start_sample:end_sample] - t[start_sample]
        
        # Soft envelope (attack/release)
        envelope = np.sin(np.pi * note_t / note_dur) ** 2
        
        # Soft sine wave
        note = np.sin(2 * np.pi * freq * note_t) * envelope * 0.08
        melody[start_sample:end_sample] += note
    
    # Make stereo
    melody_stereo = np.column_stack((melody, melody))
    
    # 4. Mix all layers
    print("\n🎛️  Mixing...")
    
    # Ensure lengths
    target_len = int(DURATION * SAMPLE_RATE)
    
    # Trance (already stereo)
    trance_audio = trance_audio[:target_len]
    
    # Voice (pad or trim)
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio
    
    if len(voice_stereo) < target_len:
        padding = np.zeros((target_len - len(voice_stereo), 2))
        voice_stereo = np.vstack((voice_stereo, padding))
    else:
        voice_stereo = voice_stereo[:target_len]
    
    # Melody
    melody_stereo = melody_stereo[:target_len]
    
    # Balance: Voice prominent, trance background, melody subtle
    final_mix = (voice_stereo * 0.85) + (trance_audio * 0.4) + (melody_stereo * 0.5)
    
    # Normalize
    max_val = np.max(np.abs(final_mix))
    if max_val > 0.95:
        final_mix = final_mix * (0.95 / max_val)
    
    # 5. Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/preview_comfort_{timestamp}.wav"
    
    sf.write(output_path, final_mix, SAMPLE_RATE, subtype='PCM_24')
    
    print(f"\n💾 PREVIEW SAVED: {output_path}")
    print(f"   Duration: {DURATION}s")
    print(f"   File Size: {os.path.getsize(output_path)/1e3:.1f} KB")
    
    return output_path

if __name__ == "__main__":
    generate_comfort_preview()
