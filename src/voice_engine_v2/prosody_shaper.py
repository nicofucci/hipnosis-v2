"""
VOICE ENGINE v2 - PROSODY SHAPER
Ajuste fino de prosodia post-TTS para efectos hipnóticos.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging
from scipy import signal
from typing import List, Tuple

logger = logging.getLogger("ProsodyShaper")

SAMPLE_RATE = 48000


class ProsodyShaper:
    """
    Ajusta la prosodia del audio TTS para efectos hipnóticos.
    
    - Open-loop endings: Micro fade + oscurecimiento al final
    - Pausas con variación controlada
    - Suavizado de consonantes finales
    """
    
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
    
    def apply_open_ending(
        self, 
        audio: np.ndarray, 
        fade_duration_ms: float = 180,
        lpf_cutoff: float = 3000
    ) -> np.ndarray:
        """
        Aplica efecto de "final abierto" al segmento.
        
        - Micro fade de energía (120-250 ms)
        - LPF más agresivo al final
        - Suaviza consonantes finales
        """
        fade_samples = int((fade_duration_ms / 1000) * self.sample_rate)
        
        if len(audio) < fade_samples * 2:
            return audio
        
        result = audio.copy()
        
        # 1. Crear fade out exponencial suave
        fade_curve = np.linspace(1.0, 0.0, fade_samples) ** 0.7  # Curva suave
        result[-fade_samples:] *= fade_curve
        
        # 2. Aplicar LPF progresivo al final (oscurecer)
        # Solo procesamos la última sección
        section_len = min(fade_samples * 2, len(audio))
        section = result[-section_len:]
        
        # LPF que baja progresivamente
        sos = signal.butter(2, lpf_cutoff, 'lp', fs=self.sample_rate, output='sos')
        filtered = signal.sosfilt(sos, section)
        
        # Blend: original -> filtered progresivamente
        blend = np.linspace(0.3, 1.0, section_len)
        result[-section_len:] = section * (1 - blend) + filtered * blend
        
        return result
    
    def apply_deesser(
        self, 
        audio: np.ndarray,
        threshold_db: float = -20,
        freq_range: Tuple[float, float] = (4000, 8000),
        reduction_db: float = -6
    ) -> np.ndarray:
        """
        De-esser suave para reducir sibilantes sin afectar claridad.
        """
        # Diseñar filtro bandpass para detectar sibilantes
        sos_bp = signal.butter(2, freq_range, 'bandpass', fs=self.sample_rate, output='sos')
        
        # Detectar energía en banda de sibilantes
        sibilant_band = signal.sosfilt(sos_bp, audio)
        envelope = np.abs(sibilant_band)
        
        # Suavizar envolvente
        sos_env = signal.butter(1, 50, 'lp', fs=self.sample_rate, output='sos')
        envelope = signal.sosfilt(sos_env, envelope)
        
        # Threshold
        threshold_linear = 10 ** (threshold_db / 20)
        reduction_linear = 10 ** (reduction_db / 20)
        
        # Calcular ganancia de reducción
        gain = np.ones_like(audio)
        mask = envelope > threshold_linear
        
        if np.any(mask):
            overshoot = envelope[mask] / threshold_linear
            gain[mask] = np.clip(1.0 / overshoot, reduction_linear, 1.0)
        
        # Aplicar reducción solo a la banda de sibilantes
        result = audio - sibilant_band * (1 - gain)
        
        return result
    
    def process_segments(
        self, 
        audio: np.ndarray,
        timeline: List[dict]
    ) -> np.ndarray:
        """
        Procesa el audio completo aplicando efectos según el timeline.
        """
        result = audio.copy()
        
        for segment in timeline:
            if segment.get("open_ending", False):
                start_sample = int(segment["start_time"] * self.sample_rate)
                end_sample = int(segment["end_time"] * self.sample_rate)
                
                # Aplicar open ending al segmento
                segment_audio = result[start_sample:end_sample]
                processed = self.apply_open_ending(segment_audio)
                result[start_sample:end_sample] = processed
                
                logger.debug(f"Applied open ending to segment {segment['index']}")
        
        # De-esser global suave
        result = self.apply_deesser(result)
        
        return result
