
import asyncio
import logging
import numpy as np
import soundfile as sf
import os
import sys

# Add src to path
sys.path.append(os.path.abspath("src"))

from voice_engine_v2.hypnoscript_compiler import HypnoScriptCompiler
from voice_engine_v2.elevenlabs_renderer import ElevenLabsRenderer
from sonic.trance_engine import TranceGenerator
from sonic.trance_presets import TranceProfile, GENOME_PLASTICITY
from sonic.oscillators import generate_sine_wave, soft_clip, apply_haas_effect, apply_lpf
from scipy import signal

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LimitlessEngine")

# --- PARAMETERS ---
SCRIPT_PATH = "scripts/super_learning_30min.txt"
OUTPUT_FILENAME = "storage/recordings/session_super_learning_30min_LIMITLESS.wav"
VOICE_ID = "M4v8pnLdQs6GFFneiPZ5" # Hipnosis Original Clone

# --- DSP HELPERS ---
def shift_pitch_and_formants(y, sr, n_steps=-1.5):
    # Quick simulating of pitch shift by resampling (changes speed too, but acceptable)
    # Ideally should use librosa or pyrubberband for independent shift
    # For now, using simple resampling/speed change which acts as pitch shift
    # -1.5 semitones = 2^(-1.5/12) ~ 0.917 speed
    import librosa
    return librosa.effects.pitch_shift(y, sr=sr, n_steps=n_steps)

async def generate_limitless_session():
    compiler = HypnoScriptCompiler()
    
    # 1. COMPILE SCRIPT
    logger.info("🗣️ Compiling HypnoScript to Audio...")
    with open(SCRIPT_PATH, "r") as f:
        script_content = f.read()

    compiled = compiler.compile(script_content)
    
    # Render Voice
    renderer = ElevenLabsRenderer(sample_rate=48000)
    voice_audio, timeline = renderer.render_chunks(compiled, VOICE_ID)
    
    # Save Raw Voice for debug
    sr = 48000
    raw_voice_path = OUTPUT_FILENAME.replace(".wav", "_voice_raw.wav")
    sf.write(raw_voice_path, voice_audio, sr)
    logger.info(f"🎤 Raw Voice Generated: {raw_voice_path}")

    # 2. VOICE DSP (Balanced Voice V2 Profile)
    logger.info("🎭 Applying 'Balanced Voice' DSP (-1.5 st, LPF 5kHz, Haas)...")
    
    # Convert to Stereo first for processing
    y_voc = voice_audio 
    
    # Pitch Shift
    logger.info("Applying Pitch Shift: -1.5 steps")
    y_voc = shift_pitch_and_formants(y_voc, sr, n_steps=-1.5)
    
    # LPF 5kHz (Warmth)
    y_voc = apply_lpf(y_voc, sr, cutoff=5000)
    
    # Haas Effect (Wideness)
    y_voc_stereo = apply_haas_effect(y_voc, delay_ms=25.0, sample_rate=sr)
    
    video_duration = len(y_voc) / sr
    target_duration = 30 * 60 # 30 minutes
    duration_sec = max(video_duration, target_duration)
    
    logger.info(f"⏱️ Voice Duration: {video_duration/60:.2f} min")
    logger.info(f"⏱️ Total Session Duration: {duration_sec/60:.2f} min")

    # 3. GENERATE BIO-ACOUSTIC BACKGROUND
    # Protocol: LIMITLESS
    # Carrier: 141.27 Hz (Mercury/Intellect)
    # Beat: 6.0 Hz (Super Learning Theta)
    # Genome: PLASTICITY
    
    logger.info("🌌 Generating Trance Bed (141.27Hz Carrier / 6.0Hz Theta)...")
    trance_gen = TranceGenerator(sample_rate=sr)
    
    profile = TranceProfile(
        name="Limitless Learning",
        carrier_hz=141.27,
        beat_hz=6.0,
        texture_type="pink",
        description="Super Learning Protocol",
        sub_bass_hz=42.0,
        genome=GENOME_PLASTICITY
    )
    
    y_bg = trance_gen.generate_trance_session(profile, duration_sec)
    
    # 4. SOLFEGGIO STACKING (741Hz, 528Hz) & GAMMA PULSE
    logger.info("✨ Stacking Solfeggios (741Hz, 528Hz) & Gamma...")
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    
    # Solfeggios
    # 741 Hz (Expression/Solutions - Dominant)
    s741 = generate_sine_wave(741.0, duration_sec, sample_rate=sr) * 0.08 
    # 528 Hz (Transformation - Support)
    s528 = generate_sine_wave(528.0, duration_sec, sample_rate=sr) * 0.04
    
    # Gamma Pulse (40Hz Isochronic) - Low volume cognitive booster
    # Using a 40Hz modulator on a white noise or high freq carrier usually, 
    # but here we'll use a subtle 40Hz modulation on the Solfeggios
    gamma_mod = (np.sin(2 * np.pi * 40.0 * t) + 1) / 2
    
    # Apply Gamma modulation to 741Hz (The "Knowledge" freq)
    s741_gamma = s741 * (0.8 + 0.2 * gamma_mod) # 20% modulation depth
    
    solf_mix = s741_gamma + s528
    solf_stereo = np.column_stack((solf_mix, solf_mix))
    
    # 5. MIX & MASTER (V3 VOCAL BOOST)
    logger.info("🎚️ Mixing (V3 Vocal Boost)...")
    
    # Pad voice
    voice_len = len(y_voc_stereo)
    bg_len = len(y_bg)
    
    if voice_len < bg_len:
        padding = np.zeros((bg_len - voice_len, 2))
        y_voc_stereo = np.vstack((y_voc_stereo, padding))
    
    # Align lengths
    min_len = min(len(y_voc_stereo), len(y_bg), len(solf_stereo))
    y_voc_stereo = y_voc_stereo[:min_len]
    y_bg = y_bg[:min_len]
    solf_stereo = solf_stereo[:min_len]
    
    # Levels V3
    mix = (y_voc_stereo * 0.82) + (y_bg * 0.15) + (solf_stereo * 0.05)
    
    final_mix = soft_clip(mix, threshold_db=-0.5)
    
    sf.write(OUTPUT_FILENAME, final_mix, sr)
    logger.info(f"✅ SESSION COMPLETE: {OUTPUT_FILENAME}")
    print(f"OUTPUT_FILE={OUTPUT_FILENAME}")

if __name__ == "__main__":
    asyncio.run(generate_limitless_session())
