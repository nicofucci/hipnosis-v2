"""
REALITY ENGINE - TRANCE PRESETS (PHASE 5: NEUTRAL STATES)
Definiciones sicoacústicas de estados neurofisiológicos.
Mapea intenciones neutras (Expandir, Soltar, Explorar) a genomas sonoros.
"""

from typing import NamedTuple, List, Optional
from src.sonic.models import SoundGenome
from src.sonic.binaural_library import BINAURAL_LIBRARY, get_brainwave

class TranceProfile(NamedTuple):
    name: str                 # ID legible (Neutral)
    carrier_hz: float         # Frecuencia base
    beat_hz: float            # Frecuencia target (Estado mental)
    texture_type: str         # 'pink', 'brown', 'white' 
    description: str          # Meta-data
    sub_bass_hz: float        # Ancla corporal
    genome: SoundGenome       # Bio-parámetros

# --- GENOME FAMILIES (SCIENTIFIC CALIBRATION) ---

# PLASTICITY (Was LEARNING)
# Brightness High (Alert), Coherence High (Clear), Gravity Low (Light)
GENOME_PLASTICITY = SoundGenome(
    density=0.4,
    brightness=0.8,
    motion=0.5,
    coherence=0.9,
    gravity=0.3
)

# EXPANSION (Was FLOW/ABUNDANCE)
# Density High (Containment), Gravity High (Safety), Motion Low (Calm)
GENOME_EXPANSION = SoundGenome(
    density=0.7,
    brightness=0.4,
    motion=0.2,
    coherence=0.6,
    gravity=0.8
)

# EXPLORATION (Was CREATIVE)
# Motion High (Active), Coherence Low (Flexible/Associative), Density Open
GENOME_EXPLORATION = SoundGenome(
    density=0.4,
    brightness=0.5,
    motion=0.8,
    coherence=0.4,
    gravity=0.3
)

# DISSOLUTION (Was VOID)
# Brightness Low (Dark), Motion Low (Still), Gravity High (Deep)
GENOME_DISSOLUTION = SoundGenome(
    density=0.2,
    brightness=0.05,
    motion=0.05,
    coherence=0.3,
    gravity=0.85
)

# PURE (New Phase 3: Purity)
# Maximum Coherence, Low Density (Minimal Layers), High Brightness (Clarity)
GENOME_PURE = SoundGenome(
    density=0.2,      # Minimal Pad interference
    brightness=0.9,   # High Frequency Clarity
    motion=0.1,       # Static/Stable
    coherence=1.0,    # Perfect Harmony
    gravity=0.2       # Ethereal/Light
)

# COMFORT (Phase 4: Auditory Comfort)
# Warmer sound, reduced harshness, maintains entrainment
GENOME_COMFORT = SoundGenome(
    density=0.5,      # More layers for warmth
    brightness=0.4,   # Reduced harshness (was 0.9)
    motion=0.15,      # Slight organic movement
    coherence=0.95,   # High harmony
    gravity=0.6       # Grounded/warm
)

# FOCUS (New Phase 12)
# High Coherence (Clear), Low Motion (Stable), Medium Brightness (Alert but not harsh)
GENOME_FOCUS = SoundGenome(
    density=0.6,      # Solid presence
    brightness=0.6,   # Alertness (Alpha/Beta)
    motion=0.05,      # STATIC (No pumping)
    coherence=0.95,   # Musical Harmony (Just Intonation)
    gravity=0.5       # Balanced
)

# DICCIONARIO MAESTRO DE ESTADOS (STATE ORIENTED)
TRANCE_PROFILES = {
    # --- 1. STATE: PLASTICITY (Aprender/Enfocar) ---
    "STATE_PLASTICITY": TranceProfile(
        name="Neural Plasticity",
        carrier_hz=220.0,     # A3 (Claridad)
        beat_hz=get_brainwave("THETA").target_hz, # 6.0Hz (Memorización/Recall)
        texture_type="pink",  
        description="Estado de absorción y claridad mental.",
        sub_bass_hz=42.0,     
        genome=GENOME_PLASTICITY
    ),

    # --- 2. STATE: EXPANSION (Fluir/Recibir) ---
    "STATE_EXPANSION": TranceProfile(
        name="Vital Expansion",
        carrier_hz=136.1,     # OM (Tierra)
        beat_hz=get_brainwave("THETA").target_hz, # 6.0Hz (Receptividad)
        texture_type="pink",  
        description="Estado de seguridad y apertura.",
        sub_bass_hz=38.0,     
        genome=GENOME_EXPANSION
    ),
    
    # --- 3. STATE: EXPLORATION (Crear/Imaginar) ---
    "STATE_EXPLORATION": TranceProfile(
        name="Inner Exploration",
        carrier_hz=174.0,     # Frecuencia unificadora
        beat_hz=get_brainwave("THETA").target_hz, # 6.0Hz
        texture_type="pink", 
        description="Asociación libre y flexibilidad cognitiva.",
        sub_bass_hz=40.0,
        genome=GENOME_EXPLORATION
    ),
    
    # --- 4. STATE: DISSOLUTION (Soltar/Sanar) ---
    "STATE_DISSOLUTION": TranceProfile(
        name="Ego Dissolution",
        carrier_hz=110.0,     
        beat_hz=get_brainwave("DELTA").target_hz, # 3.0Hz
        texture_type="brown", 
        description="Desestructuración y descanso profundo.",
        sub_bass_hz=34.0,     
        genome=GENOME_DISSOLUTION
    ),
    
    # --- 5. STATE: SUPER FOCUS (Trabajo Profundo) ---
    "STATE_FOCUS": TranceProfile(
        name="Super Focus",
        carrier_hz=136.1,     # OM (Grounding) but will be Chordal in engine
        beat_hz=get_brainwave("ALPHA").target_hz, # 10.0Hz
        texture_type="pink",  # Pink noise for masking
        description="Estado de flujo de trabajo y concentración de alto rendimiento.",
        sub_bass_hz=50.0,     # Higher sub for alertness
        genome=GENOME_FOCUS
    ),
    
    # --- 5. ANCHORS (Renamed to Neutral) ---
    "STATE_COHERENCE": TranceProfile( # Was LOVE/528
        name="Heart Coherence (528Hz)",
        carrier_hz=528.0,     
        beat_hz=6.0,          
        texture_type="pink",
        description="Sincronización cardíaca.",
        sub_bass_hz=63.0,     
        genome=GENOME_PLASTICITY # Light attributes
    ),
    
    "STATE_VISION": TranceProfile( # Was PINEAL
        name="Pineal Activation (963Hz)",
        carrier_hz=963.0,     
        beat_hz=get_brainwave("THETA_SCHUMANN").target_hz, # 7.83Hz
        texture_type="pink",
        description="Activación de la glándula pineal y consciencia superior.",
        sub_bass_hz=45.0,     
        genome=GENOME_PURE # Optimized for Spectral Purity
    ),
    
    # --- STATE_VISION_COMFORT (Phase 4: Comfort Edition) ---
    "STATE_VISION_COMFORT": TranceProfile(
        name="Pineal Activation Comfort (963Hz)",
        carrier_hz=963.0,     
        beat_hz=get_brainwave("THETA_SCHUMANN").target_hz, # 7.83Hz
        texture_type="brown",  # Warmer than pink
        description="Activación pineal con audio confortable (brillo reducido).",
        sub_bass_hz=45.0,     
        genome=GENOME_COMFORT  # Warm, non-harsh
    ),
    
    # --- 6. STATE: MARKET MODE (888Hz - Abundance) ---
    "STATE_MARKET_MODE": TranceProfile(
        name="Abundance Flow (888Hz)",
        carrier_hz=888.0,
        beat_hz=get_brainwave("ALPHA").target_hz, # 10.0Hz (Flow)
        texture_type="pink",
        description="Frecuencia maestra de abundancia y manifestación.",
        sub_bass_hz=44.0, # Root Chakra mod
        genome=GENOME_PURE # Optimized for Spectral Purity
    ),
    # --- 6. STATE: DEEP FOCUS (Phase 15 Architecture) ---
    "STATE_DEEP_FOCUS": TranceProfile(
        name="Deep Focus (Pentatonic)",
        carrier_hz=136.1,     # Om
        beat_hz=get_brainwave("ALPHA").target_hz, # 10.0Hz
        texture_type="brown", # Stability
        description="Arquitectura de foco profundo con escalas pentatónicas y solfeggio.",
        sub_bass_hz=42.0,
        genome=GENOME_FOCUS   # Stable
    ),
    
    # --- 8. STATE: CONNECTION (Telepatía - 639Hz) ---
    "STATE_CONNECTION": TranceProfile(
        name="Telepathic Sync (639Hz)",
        carrier_hz=639.0,
        beat_hz=get_brainwave("THETA").target_hz, # 6.0Hz
        texture_type="pink",  
        description="Sincronización cerebral y disolución de fronteras.",
        sub_bass_hz=40.0,     # Gamma Carrier Link (40Hz)
        genome=GENOME_PURE # Optimized for Spectral Purity
    )
}

def get_trance_profile(key_or_verb: str) -> TranceProfile:
    """
    Mapea verbos neutros a estados neurofisiológicos.
    """
    key = key_or_verb.upper().replace(" ", "_")
    
    if key in TRANCE_PROFILES:
        return TRANCE_PROFILES[key]
        
    mappings = {
        # EXPANSION (Flow/Abundancia)
        "EXPANDIR": "STATE_EXPANSION", "FLUIR": "STATE_EXPANSION", 
        "RECIBIR": "STATE_EXPANSION", "ABRIR": "STATE_EXPANSION",
        "DINERO": "STATE_EXPANSION", "ABUNDANCIA": "STATE_EXPANSION", # Backward compat
        
        # PLASTICITY (Aprender/Foco)
        "APRENDER": "STATE_PLASTICITY", "ENFOCAR": "STATE_PLASTICITY",
        "ESTUDIAR": "STATE_PLASTICITY", "CLARIDAD": "STATE_PLASTICITY",
        
        # EXPLORATION (Crear/Imaginar)
        "CREAR": "STATE_EXPLORATION", "EXPLORAR": "STATE_EXPLORATION",
        "IMAGINAR": "STATE_EXPLORATION", "JUGAR": "STATE_EXPLORATION",
        
        # DISSOLUTION (Soltar/Dormir)
        "SOLTAR": "STATE_DISSOLUTION", "DORMIR": "STATE_DISSOLUTION",
        "SANAR": "STATE_DISSOLUTION", "DESCANSAR": "STATE_DISSOLUTION",
        "VACIO": "STATE_DISSOLUTION",
        
        # FOCUS (Trabajo)
        "TRABAJAR": "STATE_FOCUS", "SUPER": "STATE_FOCUS",
        "FOCUS": "STATE_FOCUS", "CONCENTRACION": "STATE_FOCUS",
        
        # ANCHORS
        "AMAR": "STATE_COHERENCE", "UNIR": "STATE_COHERENCE",
        "VER": "STATE_VISION", "CONECTAR": "STATE_VISION",
        "DINERO": "STATE_MARKET_MODE", "ABUNDANCIA": "STATE_MARKET_MODE"
    }
    
    profile_key = mappings.get(key, "STATE_DISSOLUTION") 
    return TRANCE_PROFILES[profile_key]
