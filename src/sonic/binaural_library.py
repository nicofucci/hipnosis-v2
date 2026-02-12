"""
REALITY ENGINE - BINAURAL LIBRARY
Definiciones científicas de estados de onda cerebral.
"""

from typing import NamedTuple

class BrainwaveState(NamedTuple):
    name: str
    range_hz: tuple[float, float]
    target_hz: float  # Frecuencia óptima central
    description: str
    clinical_use: str

BINAURAL_LIBRARY = {
    "DELTA_DEEP": BrainwaveState(
        "Delta Profundo", (0.5, 2.0), 1.0,
        "Sueño profundo sin sueños, regeneración física",
        "Insomnio, Sanación Física, Recuperación Inmune"
    ),
    "DELTA": BrainwaveState(
        "Delta Estándar", (2.0, 4.0), 3.0,
        "Sueño profundo, acceso al inconsciente",
        "Meditación profunda, Empatía, Intuición"
    ),
    "THETA": BrainwaveState(
        "Theta Místico", (4.0, 8.0), 6.0,
        "Meditación profunda, sueño REM, creatividad",
        "Hipnosis, Memoria, Aprendizaje Acelerado"
    ),
    "THETA_SCHUMANN": BrainwaveState(
        "Theta Schumann", (7.8, 7.9), 7.83,
        "Resonancia de la Tierra, Grounding",
        "Sincronización hemisférica, Bienestar general"
    ),
    "ALPHA": BrainwaveState(
        "Alpha", (8.0, 14.0), 10.0,
        "Relajación despierta, enfoque suave",
        "Reducción de estrés, Visualización, Aprendizaje"
    ),
    "BETA": BrainwaveState(
        "Beta", (14.0, 30.0), 20.0,
        "Atención activa, pensamiento analítico",
        "Concentración, Resolución de problemas, Energía"
    ),
    "GAMMA": BrainwaveState(
        "Gamma", (30.0, 100.0), 40.0,
        "Procesamiento cognitivo alto, Insight, 'Binding'",
        "Claridad Mental, Meditación Avanzada, Peak Performance"
    ),
    "LAMBDA": BrainwaveState(
        "Lambda", (100.0, 200.0), 111.0,
        "Estados místicos de muy alta frecuencia",
        "Experiencias fuera del cuerpo, Consciencia Cósmica"
    )
}

def get_brainwave(key: str) -> BrainwaveState:
    return BINAURAL_LIBRARY.get(key, BINAURAL_LIBRARY["THETA"])
