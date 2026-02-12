"""
REALITY ENGINE - PROSODY CONTROLLER
Controlador de ritmo, pausas y dinámica para la voz terapéutica.
Responsable de manipular el audio RAW del TTS para ajustarlo a requisitos clínicos.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging

logger = logging.getLogger("ProsodyController")
logger.setLevel(logging.INFO)

SAMPLE_RATE = 48000
DTYPE = np.float32

class ProsodyController:
    """
    Controlador de Prosodia.
    Manipula arrays de audio para insertar silencios y normalizar niveles.
    """
    
    def __init__(self):
        self.target_lufs_voice = -18.0 # Nivel objetivo para voz (aprox RMS)

    def apply_pacing(self, audio: np.ndarray, pause_ms: int) -> np.ndarray:
        """
        Inserta silencio al final del segmento de audio.
        
        Args:
            audio: Array float32 (mono).
            pause_ms: Milisegundos de silencio a añadir.
            
        Returns:
            np.ndarray: Audio concatenado con silencio.
        """
        if pause_ms <= 0:
            return audio
            
        num_silence_samples = int((pause_ms / 1000.0) * SAMPLE_RATE)
        silence = np.zeros(num_silence_samples, dtype=DTYPE)
        
        return np.concatenate((audio, silence))

    def normalize_voice(self, audio: np.ndarray) -> np.ndarray:
        """
        Normaliza el audio de voz a un nivel RMS consistente.
        Las voces TTS a veces varían en volumen.
        
        Args:
            audio: Array float32.
            
        Returns:
            np.ndarray: Audio normalizado.
        """
        # Calcular RMS actual
        rms = np.sqrt(np.mean(audio**2))
        
        if rms == 0:
            return audio
            
        # Convertir target dBFS a linear scaler
        # Ref: Full scale sine wave has RMS 0.707 (-3 dBFS). 
        # Square wave 1.0 has RMS 1.0 (0 dBFS).
        # Usaremos calibración simple: Target RMS aprox 0.1 (-20dB)
        # target_rms = 10^(target_db / 20)
        
        target_rms = 10.0 ** (self.target_lufs_voice / 20.0)
        
        gain = target_rms / rms
        
        # Evitar amplificación extrema de ruido (cap max gain)
        gain = min(gain, 5.0) 
        
        normalized = audio * gain
        
        # Soft Clip para seguridad (evitar > 1.0)
        normalized = np.clip(normalized, -1.0, 1.0)
        
        return normalized
