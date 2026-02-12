"""
REALITY ENGINE - BIOFEEDBACK CONTROL
Cerebro cibernético que adapta el genoma sonoro en función de señales fisiológicas (HRV).
"""

from dataclasses import dataclass
from typing import Optional
import time
import logging
from src.sonic.models import SoundGenome

logger = logging.getLogger("Biofeedback")

@dataclass
class BioMonitorState:
    """
    Estado fisiológico del usuario en un momento dado.
    """
    timestamp: float
    hrv_value: float       # Valor crudo (SDNN o rMSSD)
    hrv_baseline: float    # Línea base del usuario (media móvil)
    stress_level: float    # 0.0 (Zen) - 1.0 (Pánico) - Derivado de HRV

class BioAdjustment:
    """
    Lógica de control adaptativo.
    """
    
    @staticmethod
    def adjust_genome(genome: SoundGenome, bio_state: BioMonitorState, state_type: str) -> SoundGenome:
        """
        Calcula un nuevo genoma basado en la diferencia entre HRV actual y baseline.
        
        Principios:
        - HRV > Baseline (Relax): Profundizar el estado (Gravity+, Motion-).
        - HRV < Baseline (Stress): Aumentar seguridad (Brightness+, Gravity-).
        """
        
        # Calcular delta (Positivo = Relax, Negativo = Stress)
        # Normalizamos a rango -1.0 a 1.0 aprox
        # Gain Factor increased to 5.0 (Sensitivity)
        delta_raw = (bio_state.hrv_value - bio_state.hrv_baseline) / max(1.0, bio_state.hrv_baseline)
        delta_norm = delta_raw * 5.0
        delta = max(-1.0, min(1.0, delta_norm))
        
        # Adaptive Gain based on Magnitude
        # If stress is high (delta near -1), we react faster.
        # Minimal step 0.01, Max step 0.1 per frame (10Hz) -> 1.0 per second!
        gain = 0.02 + (0.08 * abs(delta))
        
        logger.info(f"❤️ Biofeedback: HRV={bio_state.hrv_value} Delta={delta:.2f} Gain={gain:.3f}")
        
        # Copia base para modificar
        new_g = SoundGenome(
            density=genome.density,
            brightness=genome.brightness,
            motion=genome.motion,
            coherence=genome.coherence,
            gravity=genome.gravity
        )
        
        # Threshold lowered to 0.05 for higher responsiveness
        THRESHOLD = 0.05
        
        # Reglas por Estado
        # Check substrings carefully (case sensitive in python usually but intended logic is robust)
        st = state_type.upper()
        
        if "EXPANSION" in st or "FLOW" in st or "VITAL" in st:
             # STATE_EXPANSION
             if delta > THRESHOLD: # Relaxing -> Deepen
                 new_g.gravity = min(1.0, new_g.gravity + gain)
             elif delta < -THRESHOLD: # Stress -> Add Light/Safety
                 new_g.brightness = min(1.0, new_g.brightness + gain)
                 new_g.density = min(1.0, new_g.density + (gain * 0.5)) # Also solidify
                 
        elif "PLASTICITY" in st or "LEARNING" in st or "NEURAL" in st:
            # STATE_PLASTICITY
            if delta < -THRESHOLD: # Stress/Overwhelmed -> Reduce Motion/Stimulus
                new_g.motion = max(0.1, new_g.motion - gain)
                new_g.density = max(0.1, new_g.density - (gain * 0.5)) # Give space
            
        elif "EXPLORATION" in st or "CREATIVE" in st or "INNER" in st:
            # STATE_EXPLORATION
            if delta > THRESHOLD: # Relaxing -> Allow more Chaos (Lower Coherence)
                new_g.coherence = max(0.0, new_g.coherence - gain)
            elif delta < -THRESHOLD: # Stress -> Stabilize
                new_g.coherence = min(1.0, new_g.coherence + gain)
                
        elif "DISSOLUTION" in st or "VOID" in st or "EGO" in st:
            # STATE_DISSOLUTION
            if delta > THRESHOLD: # Relaxing -> Allow Void (Lower Density)
                 new_g.density = max(0.0, new_g.density - gain)
            elif delta < -THRESHOLD: # Stress (Fear of void) -> Add Anchor (Sub-bass)
                 new_g.gravity = min(1.0, new_g.gravity + (gain * 1.5)) # Strong anchor
                 new_g.brightness = min(1.0, new_g.brightness + (gain * 0.5)) # Little light
        
        return new_g
