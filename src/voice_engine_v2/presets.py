"""
VOICE ENGINE v2 - PRESETS
Configuraciones predefinidas para diferentes estilos de hipnosis.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class VoicePreset:
    """Configuración de preset para Voice Engine v2."""
    name: str
    pause_range: Tuple[float, float]  # (min, max) en segundos
    layer2_gain_db: float
    layer2_pitch_semitones: float
    layer2_stretch_pct: float
    breath_gain_db: float
    lpf_final_hz: float
    breath_bandpass: Tuple[float, float] = (200, 900)  # Hz
    compression_attack_ms: float = 50.0
    compression_release_ms: float = 500.0
    tilt_eq_low_freq: float = 500.0
    tilt_eq_high_freq: float = 5000.0
    gate_threshold_db: float = -100.0 # Default OFF
    gate_release_ms: float = 200.0
    hpf_start_hz: float = 20.0


# --- Presets Principales ---

DEEP_TRANCE_V1 = VoicePreset(
    name="deep_trance_v1",
    pause_range=(0.45, 1.25),
    layer2_gain_db=-24.0,
    layer2_pitch_semitones=-2.0,
    layer2_stretch_pct=6.0,
    breath_gain_db=-45.0,
    lpf_final_hz=5500.0,
    breath_bandpass=(200, 900),
    compression_attack_ms=50.0,
    compression_release_ms=500.0
)

FOCUS_ALPHA_V1 = VoicePreset(
    name="focus_alpha_v1",
    pause_range=(0.25, 0.75),
    layer2_gain_db=-20.0,
    layer2_pitch_semitones=-1.0,
    layer2_stretch_pct=3.0,
    breath_gain_db=-48.0,
    lpf_final_hz=6200.0,
    breath_bandpass=(250, 800),
    compression_attack_ms=30.0,
    compression_release_ms=300.0
)

PURE_VOICE_V1 = VoicePreset(
    name="pure_voice_v1",
    pause_range=(0.45, 0.9),
    layer2_gain_db=-144.0,  # OFF
    layer2_pitch_semitones=-1.0,  # Irrelevant
    layer2_stretch_pct=0.0,
    breath_gain_db=-144.0,  # OFF
    lpf_final_hz=12000.0,   # Clean LPF
    breath_bandpass=(250, 800),
    compression_attack_ms=30.0,
    compression_release_ms=300.0,
    tilt_eq_low_freq=0.0, # Disable tilt if possible or minimal
    tilt_eq_high_freq=20000.0,
    gate_threshold_db=-65.0, # Slightly lower to catch tails
    gate_release_ms=800.0,   # Long release for "enveloping" fade out
    hpf_start_hz=80.0        # Remove low rumble/buzz
)

# Registro de presets disponibles
PRESETS = {
    "deep_trance_v1": DEEP_TRANCE_V1,
    "focus_alpha_v1": FOCUS_ALPHA_V1,
    "pure_voice_v1": PURE_VOICE_V1,
}


def get_preset(name: str) -> VoicePreset:
    """Obtiene un preset por nombre."""
    if name not in PRESETS:
        raise ValueError(f"Preset '{name}' no encontrado. Disponibles: {list(PRESETS.keys())}")
    return PRESETS[name]
