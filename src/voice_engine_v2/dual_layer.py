"""
VOICE ENGINE v2 - DUAL LAYER VOICE
Genera la capa subconsciente de doble voz para efecto hipnótico profundo.

Layer 1 (Consciente): Voz principal limpia
Layer 2 (Subconsciente): Versión procesada que "se siente" pero no se oye conscientemente

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging
from scipy import signal

logger = logging.getLogger("DualLayer")

SAMPLE_RATE = 48000


class DualLayerVoice:
    """
    Generador de doble capa de voz.
    
    La capa subconsciente se genera a partir de la voz principal con:
    - Nivel reducido (-20 a -26 dB)
    - Pitch más grave (-1 a -2 semitonos)
    - Time-stretch leve (+3% a +8%)
    - EQ más oscura
    - Compresión suave "blur"
    """
    
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
    
    def generate_layer2(
        self,
        audio_main: np.ndarray,
        gain_db: float = -24.0,
        pitch_semitones: float = -2.0,
        stretch_pct: float = 6.0,
        lpf_cutoff: float = 4000.0
    ) -> np.ndarray:
        """
        Genera la capa subconsciente a partir del audio principal.
        
        Args:
            audio_main: Audio de la voz principal.
            gain_db: Nivel de la capa sub (-20 a -26 dB típico).
            pitch_semitones: Cambio de pitch (-1 a -2 semitonos).
            stretch_pct: Porcentaje de time-stretch (3-8%).
            lpf_cutoff: Frecuencia de corte del LPF oscuro.
            
        Returns:
            Audio de la capa subconsciente.
        """
        logger.info(f"🔮 Generando Layer2: {gain_db}dB, {pitch_semitones}st, +{stretch_pct}% stretch")
        
        # 1. Pitch shift usando resampling simple (preserva algo de formantes)
        audio_layer2 = self._pitch_shift(audio_main, pitch_semitones)
        
        # 2. Time stretch usando resampling inverso
        audio_layer2 = self._time_stretch(audio_layer2, stretch_pct)
        
        # 3. EQ oscura - reducir agudos
        audio_layer2 = self._apply_dark_eq(audio_layer2, lpf_cutoff)
        
        # 4. Compresión suave "blur"
        audio_layer2 = self._apply_blur_compression(audio_layer2)
        
        # 5. Aplicar ganancia
        gain_linear = 10 ** (gain_db / 20)
        audio_layer2 *= gain_linear
        
        return audio_layer2
    
    def _pitch_shift(self, audio: np.ndarray, semitones: float) -> np.ndarray:
        """
        Pitch shift simple usando resampling.
        No preserva formantes perfectamente, pero es suficiente para -2 semitonos.
        """
        # Factor de cambio de frecuencia
        # semitone = 2^(1/12), so n semitones = 2^(n/12)
        factor = 2 ** (semitones / 12.0)
        
        # Para bajar pitch, necesitamos más samples (stretch) y luego resample
        # Esto es una aproximación simple sin librosa
        
        # Resample a una frecuencia diferente
        original_len = len(audio)
        new_len = int(original_len / factor)
        
        if new_len == original_len:
            return audio.copy()
        
        # Resample
        result = signal.resample(audio, new_len)
        
        # Ajustar longitud final al original
        if len(result) < original_len:
            # Pad con silencio
            result = np.pad(result, (0, original_len - len(result)))
        else:
            # Truncar
            result = result[:original_len]
        
        return result
    
    def _time_stretch(self, audio: np.ndarray, stretch_pct: float) -> np.ndarray:
        """
        Time stretch simple (hace el audio más lento).
        """
        if stretch_pct <= 0:
            return audio.copy()
        
        # Nuevo largo
        stretch_factor = 1.0 + (stretch_pct / 100.0)
        new_len = int(len(audio) * stretch_factor)
        
        # Interpolar
        indices = np.linspace(0, len(audio) - 1, new_len)
        result = np.interp(indices, np.arange(len(audio)), audio)
        
        return result.astype(np.float32)
    
    def _apply_dark_eq(self, audio: np.ndarray, lpf_cutoff: float) -> np.ndarray:
        """
        Aplica EQ oscura: LPF + reducción adicional de agudos.
        """
        # LPF principal
        sos = signal.butter(3, lpf_cutoff, 'lp', fs=self.sample_rate, output='sos')
        result = signal.sosfilt(sos, audio)
        
        # Reducir más la banda 4-8 kHz
        sos_notch = signal.butter(2, [4000, 8000], 'bandpass', fs=self.sample_rate, output='sos')
        high_band = signal.sosfilt(sos_notch, audio)
        
        # Restar una porción de esa banda
        result = result - (high_band * 0.3)
        
        return result.astype(np.float32)
    
    def _apply_blur_compression(
        self, 
        audio: np.ndarray,
        threshold_db: float = -20,
        ratio: float = 3.0,
        attack_ms: float = 30,
        release_ms: float = 200
    ) -> np.ndarray:
        """
        Compresión suave para crear efecto "blur".
        """
        # Calcular envolvente
        envelope = np.abs(audio)
        
        # Suavizar con attack/release
        attack_coef = np.exp(-1.0 / (attack_ms * self.sample_rate / 1000.0))
        release_coef = np.exp(-1.0 / (release_ms * self.sample_rate / 1000.0))
        
        # Envelope follower simple
        smoothed_env = np.zeros_like(envelope)
        current = 0.0
        
        for i in range(len(envelope)):
            if envelope[i] > current:
                current = attack_coef * current + (1 - attack_coef) * envelope[i]
            else:
                current = release_coef * current + (1 - release_coef) * envelope[i]
            smoothed_env[i] = current
        
        # Calcular ganancia de compresión
        threshold_linear = 10 ** (threshold_db / 20)
        
        gain = np.ones_like(audio)
        above_threshold = smoothed_env > threshold_linear
        
        if np.any(above_threshold):
            overshoot_db = 20 * np.log10(smoothed_env[above_threshold] / threshold_linear + 1e-10)
            gain_reduction_db = overshoot_db * (1 - 1/ratio)
            gain[above_threshold] = 10 ** (-gain_reduction_db / 20)
        
        return audio * gain
    
    def align_layers(
        self, 
        layer1: np.ndarray, 
        layer2: np.ndarray
    ) -> tuple:
        """
        Alinea las dos capas al mismo largo.
        """
        max_len = max(len(layer1), len(layer2))
        
        # Pad la capa más corta
        if len(layer1) < max_len:
            layer1 = np.pad(layer1, (0, max_len - len(layer1)))
        if len(layer2) < max_len:
            layer2 = np.pad(layer2, (0, max_len - len(layer2)))
        
        return layer1, layer2
