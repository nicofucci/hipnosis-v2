"""
DECONSTRUCTOR — Mid/Side Processor
Separate stereo audio into Mid (center) and Side (difference) for precise control
over voice placement, stereo width, and phase coherence.
"""

import logging
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

logger = logging.getLogger("Deconstructor.MidSide")


def encode_midside(stereo: np.ndarray) -> tuple:
    """
    Convert stereo to Mid/Side encoding.
    Mid  = (L + R) / 2  → Center content (voice, bass)
    Side = (L - R) / 2  → Stereo difference (ambience, spatial effects)
    """
    if stereo.ndim == 1:
        return stereo, np.zeros_like(stereo)

    L = stereo[:, 0]
    R = stereo[:, 1]
    mid = (L + R) / 2.0
    side = (L - R) / 2.0
    return mid, side


def decode_midside(mid: np.ndarray, side: np.ndarray) -> np.ndarray:
    """
    Convert Mid/Side back to stereo.
    L = Mid + Side
    R = Mid - Side
    """
    L = mid + side
    R = mid - side
    return np.column_stack((L, R))


def center_voice_audio(audio: np.ndarray, sr: int, voice_range=(80, 4000)) -> np.ndarray:
    """
    Center the voice frequencies while preserving stereo field for non-voice content.
    Uses frequency-dependent M/S processing:
    - Voice band (80-4000 Hz): Force to center (reduce side)
    - Sub-bass (<80 Hz): Force to center (mono bass for power)
    - Above 4kHz: Keep stereo (ambience, air, shimmer)
    """
    if audio.ndim == 1:
        return np.column_stack((audio, audio))

    mid, side = encode_midside(audio)

    # Design bandpass filter for voice range
    lo, hi = voice_range
    nyq = sr / 2
    b_voice, a_voice = butter(4, [lo/nyq, min(hi/nyq, 0.99)], btype='bandpass')

    # Extract voice-band side content
    side_voice = filtfilt(b_voice, a_voice, side)

    # Remove voice-band from side → centers the voice
    side_processed = side - side_voice * 0.85  # Keep 15% for subtle width

    # Also mono the sub-bass
    b_sub, a_sub = butter(4, 80/nyq, btype='lowpass')
    side_sub = filtfilt(b_sub, a_sub, side_processed)
    side_processed = side_processed - side_sub * 0.9  # Keep 10% sub width

    result = decode_midside(mid, side_processed)

    logger.info(f"Voice centered (range={voice_range}Hz)")
    return result


def widen_stereo(audio: np.ndarray, factor: float = 1.5) -> np.ndarray:
    """
    Adjust stereo width.
    factor = 0 → mono
    factor = 1 → unchanged
    factor = 2 → doubled stereo width (more immersive)
    """
    if audio.ndim == 1:
        return np.column_stack((audio, audio))

    mid, side = encode_midside(audio)
    side_widened = side * factor
    result = decode_midside(mid, side_widened)

    # Prevent clipping
    peak = np.max(np.abs(result))
    if peak > 0.99:
        result = result * (0.99 / peak)

    logger.info(f"Stereo width adjusted: factor={factor}")
    return result


def optimize_coherence(
    audio: np.ndarray,
    sr: int,
    target_coherence: float = 0.85,
) -> np.ndarray:
    """
    Adjust L/R correlation to a target coherence level.
    Higher coherence → more mono-like, lower → more stereo.

    For hypnosis: 0.80-0.90 is optimal (cohesive sound + binaural effect).
    """
    if audio.ndim == 1:
        return np.column_stack((audio, audio))

    L = audio[:, 0]
    R = audio[:, 1]

    # Current coherence
    current = float(np.corrcoef(L, R)[0, 1])

    if abs(current - target_coherence) < 0.02:
        logger.info(f"Coherence already at target: {current:.3f}")
        return audio

    mid, side = encode_midside(audio)

    # Adjust side level to achieve target coherence
    # Higher side = lower coherence, lower side = higher coherence
    if current < target_coherence:
        # Need more coherence → reduce side
        reduction = (target_coherence - current) / (1 - current + 1e-10)
        side_adjusted = side * (1 - reduction * 0.7)
    else:
        # Need less coherence → boost side
        boost = (current - target_coherence) / (current + 1e-10)
        side_adjusted = side * (1 + boost * 0.5)

    result = decode_midside(mid, side_adjusted)

    # Verify
    new_coherence = float(np.corrcoef(result[:, 0], result[:, 1])[0, 1])
    logger.info(f"Coherence adjusted: {current:.3f} → {new_coherence:.3f} (target={target_coherence})")

    # Prevent clipping
    peak = np.max(np.abs(result))
    if peak > 0.99:
        result = result * (0.99 / peak)

    return result


def analyze_midside(audio: np.ndarray, sr: int) -> dict:
    """
    Analyze the Mid/Side balance of a stereo signal.
    Returns detailed metrics for diagnostic purposes.
    """
    if audio.ndim == 1:
        return {"is_mono": True, "mid_energy": 1.0, "side_energy": 0.0, "ratio": float('inf')}

    mid, side = encode_midside(audio)

    mid_rms = float(np.sqrt(np.mean(mid ** 2)))
    side_rms = float(np.sqrt(np.mean(side ** 2)))

    L, R = audio[:, 0], audio[:, 1]
    coherence = float(np.corrcoef(L, R)[0, 1])

    return {
        "is_mono": False,
        "mid_rms": round(mid_rms, 6),
        "side_rms": round(side_rms, 6),
        "mid_db": round(20 * np.log10(mid_rms + 1e-10), 1),
        "side_db": round(20 * np.log10(side_rms + 1e-10), 1),
        "ms_ratio": round(mid_rms / (side_rms + 1e-10), 2),
        "coherence": round(coherence, 4),
        "stereo_width": round(side_rms / (mid_rms + 1e-10), 4),
    }
