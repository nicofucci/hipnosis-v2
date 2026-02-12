"""
REALITY ENGINE - MIXPLAN BUILDER
Ingeniería de mezcla técnica.
Transforma SoundPlan + SessionPlan en instrucciones precisas para el RenderEngine.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import logging
from typing import List

from src.core.contracts import (
    SessionPlan, 
    SoundPlan, 
    MixPlan, 
    TrackSpec, 
    MasteringSpec
)

logger = logging.getLogger("MixPlanBuilder")
logger.setLevel(logging.INFO)

class MixPlanBuilder:
    """
    MixPlan Builder: El Ingeniero de Mezcla.
    Calcula tiempos, volúmenes y estructura de pistas.
    """
    
    def __init__(self):
        # Configuración de Mastering por defecto
        self.target_lufs = -16.0
        self.true_peak_db = -1.0
        self.fade_time_sec = 2.0

    def build_mixplan(self, session_plan: SessionPlan, sound_plan: SoundPlan) -> MixPlan:
        """
        Construye el plan de mezcla técnico.
        
        Args:
            session_plan: Para estructura temporal (fases).
            sound_plan: Para fuentes de audio.
            
        Returns:
            MixPlan: Instrucciones para renderizado.
        """
        # 1. Calcular Duración Total
        total_duration = sum(phase.duration_sec for phase in session_plan.phases)
        logger.info(f"Construyendo MixPlan. Duración Total: {total_duration}s")
        
        tracks: List[TrackSpec] = []
        
        # 2. Track Binaural
        if sound_plan.binaural_layer:
            spec = sound_plan.binaural_layer
            
            # Construir referencia para el generador
            # Formato: gen:binaural:<carrier>:<beat>
            
            # Check for Trance Engine Flag (inserted in sonic_engine)
            if hasattr(spec, 'waveform') and spec.waveform.startswith('trance_engine'):
                 # Ref: gen:trance:<profile_key>:<carrier>:<beat>
                 # We extract profile key from 'trance_engine:KEY'
                 profile_key = spec.waveform.split(':')[1]
                 source_ref = f"gen:trance:{profile_key}:{spec.carrier_hz}:{spec.target_beat_hz}"
            else:
                 source_ref = f"gen:binaural:{spec.carrier_hz}:{spec.target_beat_hz}"
            
            track = TrackSpec(
                type='binaural',
                source_type='generator',
                source_ref=source_ref,
                start_ms=0, # Inicia al principio
                gain_db=-6.0, # Margen de seguridad
                pan=0.0, # Centro (pero el generador binaural ya separa L/R)
                loop=False, # Generador es continuo
                duck_group=1 # Prioridad alta
            )
            tracks.append(track)
            
        # 3. Track Ambiente (Placeholder)
        if sound_plan.ambience_layer:
            # Lógica futura para loops de ambiente
            pass
            
        # 4. Configurar Mastering
        mastering = MasteringSpec(
            target_lufs=self.target_lufs,
            true_peak_db=self.true_peak_db,
            fade_in_sec=self.fade_time_sec,
            fade_out_sec=self.fade_time_sec
        )
        
        return MixPlan(
            tracks=tracks,
            mastering=mastering
        )
