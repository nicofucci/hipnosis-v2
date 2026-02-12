"""
DECONSTRUCTOR — Binaural Precision Injector
Generate and inject calibrated binaural beats and solfeggio tones into audio.
"""

import os
import logging
import numpy as np
import soundfile as sf
import librosa

logger = logging.getLogger("Deconstructor.BinauralInjector")

# ─── BRAINWAVE PRESETS ───────────────────────────────────────
BRAINWAVE_PRESETS = {
    "deep_sleep":    {"beat_hz": 2.0,  "carrier_hz": 150, "label": "Delta — Deep Sleep"},
    "healing":       {"beat_hz": 3.5,  "carrier_hz": 174, "label": "Delta — Healing"},
    "hypnosis":      {"beat_hz": 5.0,  "carrier_hz": 200, "label": "Theta — Hypnosis"},
    "meditation":    {"beat_hz": 6.0,  "carrier_hz": 200, "label": "Theta — Meditation"},
    "creativity":    {"beat_hz": 7.5,  "carrier_hz": 220, "label": "Theta — Creativity"},
    "relaxation":    {"beat_hz": 10.0, "carrier_hz": 250, "label": "Alpha — Relaxation"},
    "calm_focus":    {"beat_hz": 12.0, "carrier_hz": 300, "label": "Alpha — Calm Focus"},
    "focus":         {"beat_hz": 18.0, "carrier_hz": 300, "label": "Beta — Focus"},
    "alertness":     {"beat_hz": 25.0, "carrier_hz": 350, "label": "Beta — Alertness"},
    "super_learning": {"beat_hz": 40.0, "carrier_hz": 400, "label": "Gamma — Super Learning"},
    "peak_awareness": {"beat_hz": 50.0, "carrier_hz": 432, "label": "Gamma — Peak Awareness"},
}

SOLFEGGIO_FREQUENCIES = {
    174: "Pain Relief, Foundation",
    285: "Tissue Healing, Safety",
    396: "Liberation from Fear",
    417: "Facilitating Change",
    528: "DNA Repair, Transformation",
    639: "Connecting Relationships",
    741: "Awakening Intuition",
    852: "Spiritual Order",
    888: "Infinite Abundance",
    963: "Crown Chakra, Oneness",
}


def generate_binaural_layer(
    carrier_hz: float = 200,
    beat_hz: float = 6.0,
    duration_sec: float = 300,
    sr: int = 44100,
    volume_db: float = -18,
) -> np.ndarray:
    """
    Generate a pure stereo binaural beat layer.
    L = carrier_hz, R = carrier_hz + beat_hz
    Returns stereo array (samples, 2).
    """
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)

    # Pure sine waves
    left = np.sin(2 * np.pi * carrier_hz * t)
    right = np.sin(2 * np.pi * (carrier_hz + beat_hz) * t)

    # Apply volume
    amplitude = 10 ** (volume_db / 20)
    left *= amplitude
    right *= amplitude

    # Smooth fade in/out (5 seconds)
    fade_len = min(int(5 * sr), len(t) // 4)
    fade_in = np.linspace(0, 1, fade_len) ** 2   # Quadratic for smoother
    fade_out = np.linspace(1, 0, fade_len) ** 2

    left[:fade_len] *= fade_in
    left[-fade_len:] *= fade_out
    right[:fade_len] *= fade_in
    right[-fade_len:] *= fade_out

    stereo = np.column_stack((left, right))
    logger.info(f"Generated binaural: carrier={carrier_hz}Hz, beat={beat_hz}Hz, vol={volume_db}dB, dur={duration_sec}s")
    return stereo


def generate_solfeggio_layer(
    freq: float = 528,
    duration_sec: float = 300,
    sr: int = 44100,
    volume_db: float = -24,
    warmth: float = 0.15,
) -> np.ndarray:
    """
    Generate a solfeggio tone with optional harmonics for warmth.
    Returns stereo array (samples, 2) — mono-centered.
    """
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)

    # Fundamental
    tone = np.sin(2 * np.pi * freq * t)

    # Smart Warmth: reduce harmonics for high freqs to avoid "piercing" sound
    # For 963Hz, 3rd harmonic is ~2.9kHz (pain zone). Reduce warmth there.
    effective_warmth = warmth
    if freq > 700:
        effective_warmth *= 0.5
    elif freq > 400:
        effective_warmth *= 0.7

    # Warm harmonics (2nd and 3rd at reduced volume)
    if effective_warmth > 0:
        tone += effective_warmth * np.sin(2 * np.pi * (freq * 2) * t)
        tone += (effective_warmth * 0.3) * np.sin(2 * np.pi * (freq * 3) * t)

    # Normalize then apply volume
    tone = tone / np.max(np.abs(tone) + 1e-10)
    
    # Psychoacoustic Compensation: High freqs sound louder.
    # Attenuate them to match perceived loudness of lower tones.
    attenuation_db = 0
    if freq > 800:
        attenuation_db = -5.0
    elif freq > 500:
        attenuation_db = -3.0
    elif freq > 300:
        attenuation_db = -1.5

    final_db = volume_db + attenuation_db
    amplitude = 10 ** (final_db / 20)
    tone *= amplitude

    # Fade in/out (5 seconds)
    fade_len = min(int(5 * sr), len(t) // 4)
    fade_in = np.linspace(0, 1, fade_len) ** 2
    fade_out = np.linspace(1, 0, fade_len) ** 2
    tone[:fade_len] *= fade_in
    tone[-fade_len:] *= fade_out

    # Mono → Stereo (centered)
    stereo = np.column_stack((tone, tone))
    logger.info(f"Generated solfeggio: {freq}Hz, vol={final_db}dB (orig {volume_db}), warmth={effective_warmth}")
    return stereo


def inject_binaural(
    audio_path: str,
    output_path: str,
    preset: str = None,
    beat_hz: float = None,
    carrier_hz: float = None,
    volume_db: float = -18,
) -> str:
    """
    Inject a binaural beat layer into an existing audio file.
    Can use a preset name or custom beat_hz/carrier_hz values.
    """
    # Resolve preset
    if preset and preset in BRAINWAVE_PRESETS:
        p = BRAINWAVE_PRESETS[preset]
        beat_hz = beat_hz or p["beat_hz"]
        carrier_hz = carrier_hz or p["carrier_hz"]
    elif beat_hz is None:
        beat_hz = 6.0
        carrier_hz = carrier_hz or 200

    if carrier_hz is None:
        carrier_hz = 200

    # Load original
    original, sr = sf.read(audio_path)
    if original.ndim == 1:
        original = np.column_stack((original, original))

    duration = len(original) / sr

    # Generate binaural layer
    binaural = generate_binaural_layer(carrier_hz, beat_hz, duration, sr, volume_db)

    # Length match
    min_len = min(len(original), len(binaural))
    mixed = original[:min_len] + binaural[:min_len]

    # Clip to prevent clipping
    peak = np.max(np.abs(mixed))
    if peak > 0.99:
        mixed = mixed * (0.99 / peak)

    sf.write(output_path, mixed, sr)
    logger.info(f"Injected binaural into {output_path}: beat={beat_hz}Hz, carrier={carrier_hz}Hz")
    return output_path


def inject_solfeggio(
    audio_path: str,
    output_path: str,
    frequencies: list = None,
    volume_db: float = -24,
    warmth: float = 0.15,
) -> str:
    """
    Inject one or more solfeggio frequency tones into an existing audio file.
    """
    if not frequencies:
        frequencies = [528]

    # Load original
    original, sr = sf.read(audio_path)
    if original.ndim == 1:
        original = np.column_stack((original, original))

    duration = len(original) / sr
    mixed = original.copy()

    for freq in frequencies:
        layer = generate_solfeggio_layer(freq, duration, sr, volume_db, warmth)
        min_len = min(len(mixed), len(layer))
        mixed[:min_len] += layer[:min_len]

    # Prevent clipping
    peak = np.max(np.abs(mixed))
    if peak > 0.99:
        mixed = mixed * (0.99 / peak)

    sf.write(output_path, mixed, sr)
    logger.info(f"Injected solfeggio {frequencies}Hz into {output_path}")
    return output_path


def full_optimize(
    audio_path: str,
    output_path: str,
    binaural_preset: str = "hypnosis",
    binaural_volume_db: float = -18,
    solfeggio_freqs: list = None,
    solfeggio_volume_db: float = -24,
    center_voice: bool = True,
) -> dict:
    """
    Full optimization pipeline:
    1. Center voice (Mid/Side)
    2. Inject binaural beat
    3. Inject solfeggio tones
    Preserves original audio loudness — added layers go underneath.
    """
    from .midside_processor import center_voice_audio

    steps_done = []

    # Load
    audio, sr = sf.read(audio_path)
    if audio.ndim == 1:
        audio = np.column_stack((audio, audio))

    duration = len(audio) / sr

    # Step 1: Center voice
    if center_voice:
        audio = center_voice_audio(audio, sr)
        steps_done.append("voice_centered")

    # Remember original peak BEFORE adding anything
    original_peak = np.max(np.abs(audio)) + 1e-10

    # Step 2: Generate binaural layer (additive, goes under original)
    p = BRAINWAVE_PRESETS.get(binaural_preset, BRAINWAVE_PRESETS["hypnosis"])
    binaural = generate_binaural_layer(
        p["carrier_hz"], p["beat_hz"], duration, sr, binaural_volume_db
    )
    steps_done.append(f"binaural_{binaural_preset}")

    # Step 3: Generate solfeggio layers
    solf_layer = np.zeros_like(audio)
    if solfeggio_freqs:
        for freq in solfeggio_freqs:
            layer = generate_solfeggio_layer(freq, duration, sr, solfeggio_volume_db)
            min_len = min(len(solf_layer), len(layer))
            solf_layer[:min_len] += layer[:min_len]
        steps_done.append(f"solfeggio_{solfeggio_freqs}")

    # ─── PRO MIXING: RMS-Based Balance + Auto-Ducking ───
    
    # 1. Calculate RMS of the voice (original audio)
    # We use a window size of 500ms to get average loudness
    rms_window = int(0.5 * sr)
    # Convert stereo to mono for RMS calc
    mono_audio = np.mean(audio, axis=1) if audio.ndim > 1 else audio
    # Calculate global RMS (ignoring silence)
    active_mask = np.abs(mono_audio) > 0.01
    voice_rms = np.sqrt(np.mean(mono_audio[active_mask]**2)) if np.any(active_mask) else 0.1
    target_bg_rms = voice_rms * 0.15  # Background should be ~15% of voice RMS (-16dB)

    logger.info(f"Mixing: Voice RMS={voice_rms:.4f}, Target BG RMS={target_bg_rms:.4f}")

    # 2. Prepare Background Mix (Binaural + Solfeggio)
    bg_mix = np.zeros_like(audio)
    min_len = min(len(bg_mix), len(binaural))
    bg_mix[:min_len] += binaural[:min_len]

    if solfeggio_freqs:
        # Normalize solfeggio layer to avoid blowout before mixing
        solf_max = np.max(np.abs(solf_layer)) + 1e-10
        if solf_max > 0:
            solf_layer /= solf_max
            # Solfeggio should be slightly quieter than binaural base
            solf_layer *= 0.8  
        
        min_len_s = min(len(bg_mix), len(solf_layer))
        bg_mix[:min_len_s] += solf_layer[:min_len_s]

    # 3. Match BG Mix to Target RMS
    bg_rms = np.sqrt(np.mean(np.mean(bg_mix, axis=1)**2)) + 1e-10
    rms_scale = target_bg_rms / bg_rms
    bg_mix *= rms_scale

    # 4. Auto-Ducking (Sidechain)
    # Create envelope of voice
    from scipy.ndimage import gaussian_filter1d
    env = np.abs(mono_audio)
    # Smooth envelope (release time ~200ms)
    env_smooth = gaussian_filter1d(env, sigma=int(sr * 0.1))
    # Ducking gain: when voice is loud, reduce BG by ~3dB (factor 0.7)
    # Normalize envelope 0-1
    env_norm = np.clip(env_smooth / (voice_rms * 2 + 1e-10), 0, 1)
    ducking_curve = 1.0 - (env_norm * 0.35)  # Max ducking 35% (-3.5dB)

    # Apply ducking to background
    if len(ducking_curve) < len(bg_mix):
        # Pad ducking curve if shorter
        ducking_curve = np.pad(ducking_curve, (0, len(bg_mix) - len(ducking_curve)), mode='constant', constant_values=1.0)
    elif len(ducking_curve) > len(bg_mix):
        ducking_curve = ducking_curve[:len(bg_mix)]

    # Expand dims for stereo
    ducking_curve_stereo = np.column_stack((ducking_curve, ducking_curve))
    bg_mix *= ducking_curve_stereo

    # 5. Final Summation
    mixed = audio.copy()
    min_len_final = min(len(mixed), len(bg_mix))
    mixed[:min_len_final] += bg_mix[:min_len_final]

    # 6. Soft Limiter (Safe Peak Protection)
    peak = np.max(np.abs(mixed))
    threshold = np.max(np.abs(audio)) * 1.02  # Allow 2% peak growth over original
    
    if peak > threshold:
        # Soft clip only the excess
        ratio = threshold / peak
        mixed = np.tanh(mixed / threshold) * threshold

    # Final safety normalize if > 0.99
    peak_final = np.max(np.abs(mixed))
    if peak_final > 0.99:
        mixed *= (0.99 / peak_final)

    sf.write(output_path, mixed, sr)

    return {
        "output_path": output_path,
        "steps": steps_done,
        "binaural": {"preset": binaural_preset, "beat_hz": p["beat_hz"], "carrier_hz": p["carrier_hz"]},
        "solfeggio": solfeggio_freqs or [],
        "duration_sec": round(duration, 1),
    }

