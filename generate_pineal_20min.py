import os
import sys
import numpy as np
import soundfile as sf
import librosa
from scipy import signal
import logging
import asyncio
from datetime import datetime

# Add src to path
sys.path.append(os.path.abspath("src"))

from sonic.trance_engine import TranceGenerator
from sonic.trance_presets import get_trance_profile, TranceProfile
from sonic.oscillators import generate_sine_wave, apply_haas_effect, soft_clip
from voice_engine_v2.hypnoscript_compiler import HypnoScriptCompiler
from voice_engine_v2.elevenlabs_renderer import ElevenLabsRenderer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PinealDeepEngine")

# --- DSP HELPERS ---

def shift_pitch_and_formants(y, sr, n_steps=-1.5):
    """Balanced Voice: -1.5 semitones for authority without sounding artificial."""
    logger.info(f"Applying Pitch Shift: {n_steps} steps")
    # Using librosa for high quality time-stretching pitch shift
    y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=n_steps)
    return y_shifted

def apply_lpf(y, sr, cutoff=5000):
    """Remove harsh high frequencies."""
    sos = signal.butter(4, cutoff, 'lp', fs=sr, output='sos')
    return signal.sosfilt(sos, y)

# --- MAIN GENERATOR ---

async def generate_pineal_deep_session():
    script_path = "scripts/pineal_activation_20min.txt"
    output_filename = f"storage/recordings/session_pineal_activation_20min_{datetime.now().strftime('%Y%m%d_%H%M%S')}_V3_CLONED.wav"
    
    if not os.path.exists(script_path):
        logger.error(f"Script not found: {script_path}")
        return

    # 1. COMPILE VOICE (TTS)
    logger.info("🗣️ Compiling HypnoScript to Audio...")
    compiler = HypnoScriptCompiler()
    
    with open(script_path, 'r', encoding='utf-8') as f:
        script_content = f.read()

    # Parse segments
    compiled = compiler.compile(script_content)
    
    # Render segments using ElevenLabsRenderer directly
    renderer = ElevenLabsRenderer(sample_rate=48000)
    voice_id = "M4v8pnLdQs6GFFneiPZ5" # Cloned Voice (Hipnosis Original)
    
    # Render (Synchronous)
    voice_audio, timeline = renderer.render_chunks(compiled, voice_id)
    
    # Save raw voice for debug/cache
    temp_voice_path = output_filename.replace(".wav", "_voice_raw.wav")
    sf.write(temp_voice_path, voice_audio, 48000)
    logger.info(f"🎤 Raw Voice Generated: {temp_voice_path}")
    
    # 2. LOAD & PROCESS VOICE
    y_voc = voice_audio 
    sr = 48000
    
    logger.info("🎭 Applying 'Balanced Voice' DSP (-1.5 st, LPF 5kHz, Haas)...")
    y_voc = shift_pitch_and_formants(y_voc, sr, n_steps=-1.5)
    y_voc = apply_lpf(y_voc, sr, cutoff=5000)
    y_voc_stereo = apply_haas_effect(y_voc, delay_ms=25.0, sample_rate=sr)
    
    video_duration = len(y_voc) / sr
    target_duration = 20 * 60 # 20 minutes
    duration_sec = max(video_duration, target_duration)
    
    logger.info(f"⏱️ Voice Duration: {video_duration/60:.2f} min")
    logger.info(f"⏱️ Total Session Duration: {duration_sec/60:.2f} min (Extended Outro)")
    
    # 3. GENERATE BIO-ACOUSTIC BACKGROUND
    # Target: Alpha (10Hz) -> Theta (4.0Hz)
    
    logger.info("🌌 Generating Trance Bed (Alpha -> Theta 4Hz)...")
    trance_gen = TranceGenerator(sample_rate=sr)
    
    profile = get_trance_profile("STATE_EXPANSION")
    profile = profile._replace(
        name="Pineal Deep Theta",
        beat_hz=4.0, # Deep Theta
        carrier_hz=136.1
    )
    
    y_bg = trance_gen.generate_trance_session(profile, duration_sec)
    
    # 4. SOLFEGGIO STACKING (963Hz, 852Hz, 528Hz)
    logger.info("✨ Stacking Solfeggios (963, 852, 528 Hz)...")
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    
    # Solfeggios
    # 963 Hz (Dominant)
    s963 = generate_sine_wave(963.0, duration_sec, sample_rate=sr) * 0.08 
    # 852 Hz (Support)
    s852 = generate_sine_wave(852.0, duration_sec, sample_rate=sr) * 0.04
    # 528 Hz (Base)
    s528 = generate_sine_wave(528.0, duration_sec, sample_rate=sr) * 0.04
    
    # Phi Pulse (1.618 Hz) for all Solfeggios
    pulse = (np.sin(2 * np.pi * 1.618 * t) + 1) / 2
    
    solf_mix = (s963 + s852 + s528) * pulse
    solf_stereo = np.column_stack((solf_mix, solf_mix))
    
    # 5. MIX & MASTER (V3 VOCAL BOOST)
    logger.info("🎚️ Mixing (V3 Vocal Boost)...")
    
    # Pad voice to match background length
    voice_len = len(y_voc_stereo)
    bg_len = len(y_bg)
    
    if voice_len < bg_len:
        padding = np.zeros((bg_len - voice_len, 2))
        y_voc_stereo = np.vstack((y_voc_stereo, padding))
        
    # Align lengths (just in case)
    min_len = min(len(y_voc_stereo), len(y_bg), len(solf_stereo))
    y_voc_stereo = y_voc_stereo[:min_len]
    y_bg = y_bg[:min_len]
    solf_stereo = solf_stereo[:min_len]
    
    # Levels V3
    # Voice: 0.82
    # BG: 0.15
    # Solf: 0.05
    mix = (y_voc_stereo * 0.82) + (y_bg * 0.15) + (solf_stereo * 0.05)
    
    final_mix = soft_clip(mix, threshold_db=-0.5)
    
    sf.write(output_filename, final_mix, sr)
    logger.info(f"✅ SESSION COMPLETE: {output_filename}")
    
    print(f"OUTPUT_FILE={output_filename}")

if __name__ == "__main__":
    asyncio.run(generate_pineal_deep_session())
