"""
VOICE ENGINE v2 - BREATH INJECTION
Capa de respiración subliminal sincronizada con finales de frase.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging
from scipy import signal
from typing import List, Tuple

logger = logging.getLogger("BreathInjection")

SAMPLE_RATE = 48000


class BreathInjection:
    """
    Generador de capa de respiración subliminal.
    
    - Ruido rosa filtrado (200-900 Hz)
    - Nivel muy bajo (-42 a -48 dB)
    - Aparece cuando la voz cae (sidechain)
    - Sincronizado con finales abiertos (⤵)
    """
    
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
    
    def generate_pink_noise(self, duration_sec: float) -> np.ndarray:
        """Genera ruido rosa (1/f) normalizado."""
        samples = int(duration_sec * self.sample_rate)
        uneven = samples % 2
        
        # Generar en dominio de frecuencia
        X = np.random.randn(samples // 2 + 1 + uneven) + 1j * np.random.randn(samples // 2 + 1 + uneven)
        
        # Filtro 1/f
        S = np.sqrt(np.arange(len(X)) + 1.)
        y = np.fft.irfft(X / S).real
        
        if uneven:
            y = y[:-1]
        
        # Normalizar
        y = y / (np.max(np.abs(y)) + 1e-9)
        
        return y.astype(np.float32)
    
    def generate_breath_layer(
        self,
        voice_audio: np.ndarray,
        timeline: List[dict],
        gain_db: float = -45.0,
        bandpass: Tuple[float, float] = (200, 900),
        attack_ms: float = 100,
        release_ms: float = 500
    ) -> np.ndarray:
        """
        Genera la capa de respiración subliminal.
        
        Args:
            voice_audio: Audio de la voz principal.
            timeline: Timeline con marcas de finales abiertos.
            gain_db: Nivel de la capa de respiración.
            bandpass: Rango de frecuencias del ruido filtrado.
            attack_ms: Attack del sidechain.
            release_ms: Release del sidechain.
            
        Returns:
            Audio de la capa de respiración.
        """
        duration = len(voice_audio) / self.sample_rate
        
        logger.info(f"🌬️ Generando breath layer: {duration:.2f}s, {gain_db}dB")
        
        # 1. Generar ruido rosa
        pink_noise = self.generate_pink_noise(duration)
        
        # 2. Aplicar bandpass (200-900 Hz)
        sos = signal.butter(3, bandpass, 'bandpass', fs=self.sample_rate, output='sos')
        filtered_noise = signal.sosfilt(sos, pink_noise)
        
        # 3. Crear envolvente que aparece en silencios (sidechain inverso)
        sidechain_env = self._create_sidechain_envelope(
            voice_audio, 
            timeline,
            attack_ms,
            release_ms
        )
        
        # 4. Aplicar envolvente
        breath = filtered_noise * sidechain_env
        
        # 5. Aplicar ganancia final
        gain_linear = 10 ** (gain_db / 20)
        breath *= gain_linear
        
        return breath.astype(np.float32)
    
    def _create_sidechain_envelope(
        self,
        voice_audio: np.ndarray,
        timeline: List[dict],
        attack_ms: float,
        release_ms: float
    ) -> np.ndarray:
        """
        Crea envolvente que sube cuando la voz baja.
        Enfatiza los momentos después de finales abiertos.
        """
        # Detectar envolvente de voz
        voice_env = np.abs(voice_audio)
        
        # Suavizar
        sos_env = signal.butter(1, 10, 'lp', fs=self.sample_rate, output='sos')
        voice_env = signal.sosfilt(sos_env, voice_env)
        
        # Normalizar
        max_env = np.max(voice_env)
        if max_env > 0:
            voice_env = voice_env / max_env
        
        # Invertir: más respiración cuando menos voz
        base_envelope = 1.0 - voice_env
        base_envelope = np.clip(base_envelope, 0.0, 1.0)
        
        # Enfatizar después de finales abiertos
        emphasis_envelope = np.zeros_like(base_envelope)
        
        for segment in timeline:
            if segment.get("open_ending", False):
                # Punto de énfasis: después del final del segmento
                end_sample = int(segment["end_time"] * self.sample_rate)
                pause_samples = int(segment["pause_after"] * self.sample_rate)
                
                # Fade in rápido, fade out lento
                emphasis_len = min(pause_samples, len(emphasis_envelope) - end_sample)
                
                if emphasis_len > 0:
                    # Envolvente tipo "breath": sube rápido, baja lento
                    rise = int(0.1 * emphasis_len)  # 10% rise
                    fall = emphasis_len - rise
                    
                    rise_curve = np.linspace(0, 1, rise)
                    fall_curve = np.linspace(1, 0, fall) ** 0.5  # Curva suave
                    
                    emphasis_curve = np.concatenate([rise_curve, fall_curve])
                    
                    # Aplicar al punto correcto
                    actual_len = min(len(emphasis_curve), len(emphasis_envelope) - end_sample)
                    emphasis_envelope[end_sample:end_sample + actual_len] = emphasis_curve[:actual_len]
        
        # Combinar: base + énfasis en finales
        final_envelope = base_envelope * 0.3 + emphasis_envelope * 0.7
        
        # Suavizar transiciones
        sos_smooth = signal.butter(1, 5, 'lp', fs=self.sample_rate, output='sos')
        final_envelope = signal.sosfilt(sos_smooth, final_envelope)
        
        return np.clip(final_envelope, 0.0, 1.0).astype(np.float32)
