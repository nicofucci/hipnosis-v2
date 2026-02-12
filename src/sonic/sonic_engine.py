"""
REALITY ENGINE - SONIC ENGINE
Motor de decisiones creativas y terapéuticas para el audio.
Transforma un SessionPlan lógico en un SoundPlan acústico.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import logging
from typing import Optional

# Imports de Contracts (Asumimos PYTHONPATH configurado)
from src.core.contracts import (
    SessionPlan, 
    SoundPlan, 
    BinauralSpec, 
    BrainwaveTarget
)

logger = logging.getLogger("SonicEngine")
logger.setLevel(logging.INFO)

class SonicEngine:
    """
    Sonic Engine: El Compositor.
    Decide CÓMO debe sonar la sesión para cumplir el objetivo terapéutico.
    """
    
    def __init__(self):
        # Configuración por defecto
        self.default_carrier_hz = 200.0 # Frecuencia base segura y placentera
        self.default_ambience = None # Por ahora sin ambiente

    def build_sound_plan(self, session_plan: SessionPlan, goal: str = None) -> SoundPlan:
        """
        Genera el diseño sonoro para un plan de sesión dado.
        
        Args:
            session_plan: El plan lógico validado.
            goal: El objetivo de la sesión (para overrides específicos como 'transformation').
            
        Returns:
            SoundPlan: Especificación de componentes sonoros.
        """
        logger.info(f"Diseñando SoundPlan para SessionID: {session_plan.session_id}")
        
        # 1. Configurar Entrainment (Binaural)
        binaural_layer: Optional[BinauralSpec] = None
        
        if session_plan.entrainment_mode == 'binaural':
            # Determinar Frecuencia Carrier
            carrier = self.default_carrier_hz
            
            # El beat objetivo viene del plan
            target_beat = session_plan.brainwave_target.hz
            
            # OVERRIDE FOR TRANSFORMATION OR FREQUENCIES
            # Si el objetivo es 'transformation', forzamos Theta profundo (5Hz)
            # y un carrier más bajo (100Hz) para mayor profundidad.
            
            # 1. Trance Profiles (New Architecture)
            from src.sonic.trance_presets import get_trance_profile, TRANCE_PROFILES
            
            # Check if goal matches a Trance Profile Key or Mapping
            trance_key = goal.upper().replace(" ", "_") if goal else ""
            trance_profile = None
            
            # Smart Resolver
            from src.sonic.trance_presets import get_trance_profile
            # Only try to resolve if it looks like a trance request
            if goal and len(goal) > 2: 
                 trance_profile = get_trance_profile(goal)
            
            waveform_type = 'sine' # Default

            if trance_profile and trance_profile.name != "Deep Dissociation": 
                # "Deep Dissociation" es el default fallback, solo lo usamos si 
                # especificamente se pidio algo similar o si fallan otros matches.
                # Pero get_trance_profile devuelve default.
                # Mejor lógica: Check if goal is literally in keys or mappings
                pass
            
            # Simple Logic: Always try get_trance_profile. 
            # If the user asked for "Dinero", they get "ABUNDANCE_FLOW".
            # We encode the profile in the 'waveform' field so Renderer knows what to do.
            
            profile = get_trance_profile(goal) if goal else None
            
            # Check priority: Solfeggio (Hz specific) vs Trance State (Concept specific)
            from src.sonic.solfeggio_presets import get_preset
            solfeggio_preset = get_preset(goal)

            if solfeggio_preset:
                 # It is a pure frequency request (e.g. "528")
                target_beat = solfeggio_preset.binaural_beat if solfeggio_preset.binaural_beat else 4.0
                carrier = solfeggio_preset.hz
                logger.info(f"✨ ALQUIMIA SONORA: Activando Frecuencia Sagrada {solfeggio_preset.name} ({solfeggio_preset.hz}Hz)")
            
            elif profile:
                target_beat = profile.beat_hz
                carrier = profile.carrier_hz
                waveform_type = f"trance_engine:{profile.name}" # Special flag
                logger.info(f"🌀 TRANCE ENGINE: Activando Perfil {profile.name}")

            elif goal == 'transformation':
                target_beat = 5.0 # Theta
                carrier = 110.0 
                logger.info("🌌 Protocolo Transformación: Activando Ondas Theta 5Hz + Carrier 110Hz")
            
            elif goal == 'transformation':
                target_beat = 5.0 # Theta
                carrier = 110.0 # Solfeggio resonante cercano
                logger.info("🌌 Protocolo Transformación: Activando Ondas Theta 5Hz + Carrier 110Hz")
            
            binaural_layer = BinauralSpec(
                carrier_hz=carrier,
                target_beat_hz=target_beat,
                waveform='sine' 
            )
            logger.info(f"Capa Binaural configurada: Carrier={carrier}Hz, Beat={target_beat}Hz")
            
        elif session_plan.entrainment_mode == 'isochronic':
            # TODO: Implementar isocrónico en futuro
            pass
            
        # 2. Configurar Ambiente
        # (Stub para fase futura)
        ambience_layer = None
        
        # 3. Construir SoundPlan
        sound_plan = SoundPlan(
            binaural_layer=binaural_layer,
            ambience_layer=ambience_layer,
            music_layer=None
        )
        
        # Validar consistencia (Definido en user prompt requisito 10 de contracts)
        # "Nota: como SoundPlan no debe depender circularmente de SessionPlan..."
        # Haremos una validación manual aquí.
        if session_plan.entrainment_mode == 'none' and sound_plan.binaural_layer is not None:
             logger.warning("Conflicto: Entrainment 'none' pero capa binaural generada. Eliminando capa.")
             sound_plan.binaural_layer = None
             
        return sound_plan
