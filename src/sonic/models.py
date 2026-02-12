from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

class CarrierStyle(Enum):
    WARM_PAD = "warm_pad" # Standard harmonic rich pad
    BOWL = "bowl"         # Tibetan bowl style (inharmonic)
    AIRY = "airy_strings" # High frequency focus
    OCEAN = "ocean_drone" # Noise based drone

@dataclass
class IntentProfile:
    """
    Entrada del usuario/sistema para configurar la sesión.
    """
    duration: float = 600.0  # 10 min default
    target_state: str = "theta" # "theta", "alpha", "delta"
    
    # Emotional/Timbral controls
    carrier_style: CarrierStyle = CarrierStyle.WARM_PAD
    pleasantness: float = 0.8 # 0=Raw/Harsh, 1=Smooth/Lush
    sub_presence: float = 0.5 # 0-1 Volume of sub bass
    motion: float = 0.4       # 0-1 Amount of LFO/Filter movement
    
    # Structure
    intensity_curve: str = "ramp_down_then_float" # "ramp_down_then_float", "steady"

@dataclass
class SoundGenome:
    """
    Genoma Sonoro: 5 parámetros que definen todo el carácter sicoacústico.
    """
    density: float = 0.5    # 0=Void, 1=Wall of Sound
    brightness: float = 0.5 # 0=Dark/Underwater, 1=Air/Shimmer
    motion: float = 0.5     # 0=Static, 1=Chaotic/Flowing
    coherence: float = 0.5  # 0=Dissonant/Complex, 1=Consonant/Pure
    gravity: float = 0.5    # 0=Floating, 1=Heavy Grounding

@dataclass
class LayerAutomation:
    """Describe cómo cambia una capa en el tiempo."""
    start_vol: float
    end_vol: float
    # Future: Filter cutoffs, etc.

@dataclass
class SonicLayer:
    """Definición técnica de una capa de audio."""
    name: str # "Bed", "Entrainment", "Shimmer", etc.
    type: str # "synth", "binaural", "noise"
    data: dict # Parameters specific to generators
    automation: Optional[LayerAutomation] = None

@dataclass
class SoundPlan:
    """
    Plan de diseño sonoro completo. Instrucciones para TranceEngine.
    """
    title: str
    duration: float
    layers: List[SonicLayer] = field(default_factory=list)
    mastering_gain: float = 1.0
