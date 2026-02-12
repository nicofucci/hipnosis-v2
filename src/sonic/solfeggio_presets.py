
"""
SOLFEGGIO PRESETS
Definiciones de frecuencias sagradas y sus propósitos terapéuticos.
"""
from typing import NamedTuple, Optional

class FrequencyPreset(NamedTuple):
    hz: float
    name: str
    description: str
    binaural_beat: Optional[float] = None # Opcional: Beat sugerido para potenciar

SOLFEGGIO_FREQUENCIES = {
    "396": FrequencyPreset(396.0, "Liberación del Miedo", "Elimina culpas y miedos subconscientes", 4.0),
    "417": FrequencyPreset(417.0, "Transmutación", "Facilita el cambio y deshace situaciones pasadas", 5.0),
    "528": FrequencyPreset(528.0, "Milagros y ADN", "Reparación, transformación y amor", 7.83), # Schumann Resonance
    "639": FrequencyPreset(639.0, "Conexión Relacional", "Armoniza relaciones y comunicación", 6.0),
    "741": FrequencyPreset(741.0, "Despertar Intuición", "Limpieza de toxinas y expresión", 7.0),
    "852": FrequencyPreset(852.0, "Orden Espiritual", "Despertar del orden espiritual", 8.0),
    # Frecuencias Místicas/Modernas
    "777": FrequencyPreset(777.0, "Suerte y Abundancia", "Atracción de suerte y flujo divino", 7.77),
    "888": FrequencyPreset(888.0, "Abundancia Infinita", "Prosperidad financiera ilimitada", 8.0),
    "963": FrequencyPreset(963.0, "Frecuencia de Dios", "Activación Pineal y Unidad", 9.63),
}

def get_preset(key: str) -> Optional[FrequencyPreset]:
    """Recupera un preset por clave (string de la frecuencia)."""
    return SOLFEGGIO_FREQUENCIES.get(str(key))
