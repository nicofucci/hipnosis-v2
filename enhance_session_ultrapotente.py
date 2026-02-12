import os
import sys
import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import logging

# Add src to path
sys.path.append(os.path.abspath("src"))

from sonic.trance_engine import TranceGenerator
from sonic.trance_presets import get_trance_profile
from sonic.oscillators import generate_sine_wave, apply_haas_effect, soft_clip

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("UltraPotencyEngine")

def shift_pitch_and_formants(y, sr, n_steps=-3.0):
    """Baja el pitch intentando mantener algo de claridad (Deepening)."""
    logger.info(f"Applying Pitch Shift: {n_steps} steps")
    # Pitch shift
    y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=n_steps)
    return y_shifted

def enhance_session(session_id="20260210_210207"):
    job_path = f"storage/library/session_{session_id}.wav_job_1770756049"
    vocals_path = os.path.join(job_path, "vocals/session_20260210_210207_vocals.wav")
    
    if not os.path.exists(vocals_path):
        logger.error(f"Vocals not found at {vocals_path}")
        return

    # 1. LOAD VOCALS
    logger.info("🎙️ Loading Vocals...")
    y_voc, sr = librosa.load(vocals_path, sr=None)
    
    # 2. VOICE DSP: Deepening & LPF
    logger.info("🎭 Deepening Voice (Pitch Shift -1.5)...")
    y_voc_deep = shift_pitch_and_formants(y_voc, sr, n_steps=-1.5)
    
    logger.info("🔇 Applying LPF 5kHz to Voice...")
    sos_lpf = signal.butter(4, 5000, 'lp', fs=sr, output='sos')
    y_voc_clean = signal.sosfilt(sos_lpf, y_voc_deep)
    
    # 3. SPATIAL: Haas Effect
    logger.info("↔️ Widening Voice (Haas 25ms)...")
    y_voc_stereo = apply_haas_effect(y_voc_clean, delay_ms=25.0, sample_rate=sr)
    
    duration_sec = len(y_voc) / sr
    
    # 4. GENERATE INDUCTION BACKGROUND (Theta 5.5Hz)
    logger.info("🌌 Generating Theta Induction (5.5Hz)...")
    trance_gen = TranceGenerator(sample_rate=sr)
    # Use STATE_DISSOLUTION as base but modify for Theta
    profile_base = get_trance_profile("STATE_DISSOLUTION")
    # Force 5.5Hz by creating a new NamedTuple based on the old one
    # Assuming TranceProfile is a NamedTuple (immutable), we need to replace
    profile = profile_base._replace(beat_hz=5.5)
    
    # Generate background with explicit 5.5Hz beat
    y_bg = trance_gen.generate_trance_session(profile, duration_sec)
    
    # 5. SOLFEGGIO STACKING (528Hz & 963Hz)
    logger.info("✨ Stacking Solfeggios (528Hz + 963Hz)...")
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    
    s528 = generate_sine_wave(528.0, duration_sec, sample_rate=sr) * 0.05
    s963 = generate_sine_wave(963.0, duration_sec, sample_rate=sr) * 0.08 # Boosted from 0.03
    
    # Pulsing Solfeggios at Phi Ratio (1.618 Hz)
    pulse = (np.sin(2 * np.pi * 1.618 * t) + 1) / 2
    solf_mix = (s528 + s963) * pulse
    solf_stereo = np.column_stack((solf_mix, solf_mix))
    
    # 6. FINAL MIXING (V3 Refined for Vocal Clarity)
    logger.info("🎚️ Mixing Final Session (V3 - Vocal Boost)...")
    
    # Target levels: 
    # Voice:  0.82 (-2dB) -> Clear, foreground
    # BG:     0.15 (-16dB) -> Subtle foundation
    # Solf:   0.05 (-26dB) -> Barely perceptible "magic"
    
    mix = (y_voc_stereo * 0.82) + (y_bg * 0.15) + (solf_stereo * 0.05)
    
    # Soft Clipping & Master Limiter
    final_mix = soft_clip(mix, threshold_db=-0.5)
    
    output_filename = f"storage/recordings/enhanced_{session_id}_ULTRAPOTENTE_V3_VOCAL_BOOST.wav"
    sf.write(output_filename, final_mix, sr)
    
    logger.info(f"✅ SESSION ENHANCED: {output_filename}")
    return output_filename

if __name__ == "__main__":
    enhance_session()
