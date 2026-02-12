"""
REALITY ENGINE - FFT VALIDATOR
Motor de análisis espectral para validación científica de audios generados.
Detecta frecuencias dominantes para confirmar entrainment binaural/isocrónico.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import soundfile as sf
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger("FFTValidator")
logger.setLevel(logging.INFO)

class FFTValidator:
    def __init__(self):
        pass

    def analyze(self, file_path: str) -> Dict[str, Any]:
        """
        Analiza un archivo WAV y devuelve un reporte espectral.
        
        Args:
            file_path: Ruta al archivo WAV.
            
        Returns:
            Dict con 'channels', 'peaks', 'binaural_beat_detected'.
        """
        logger.info(f"Analizando FFT: {file_path}")
        
        # Leer archivo
        data, sr = sf.read(file_path)
        
        # Validar dimensiones
        if data.ndim == 1:
            data = data[:, np.newaxis] # Mono a 2D [N, 1]
            
        num_channels = data.shape[1]
        length_sec = data.shape[0] / sr
        
        report = {
            "file": file_path,
            "duration": length_sec,
            "sample_rate": sr,
            "channels": num_channels,
            "spectral_peaks": []
        }
        
        peaks = []
        
        # Análisis por canal
        for ch in range(num_channels):
            channel_data = data[:, ch]
            
            # Aplicar ventana Hanning para reducir spectral leakage
            window = np.hanning(len(channel_data))
            windowed = channel_data * window
            
            # FFT
            fft_spectrum = np.fft.rfft(windowed)
            freqs = np.fft.rfftfreq(len(windowed), d=1.0/sr)
            
            # Magnitud
            mag = np.abs(fft_spectrum)
            
            # Encontrar pico dominante
            peak_idx = np.argmax(mag)
            peak_freq = freqs[peak_idx]
            peak_conf = mag[peak_idx]
            
            # Metadatos del canal
            ch_info = {
                "channel_idx": ch,
                "dominant_hz": float(peak_freq),
                "magnitude": float(peak_conf)
            }
            report["spectral_peaks"].append(ch_info)
            peaks.append(peak_freq)
            
        # Análisis Binaural (Si es stereo)
        if num_channels == 2:
            freq_l = peaks[0]
            freq_r = peaks[1]
            diff = abs(freq_r - freq_l)
            
            report["binaural_analysis"] = {
                "left_hz": float(freq_l),
                "right_hz": float(freq_r),
                "beat_hz": float(diff),
                "is_binaural": bool(diff > 0.1) # Umbral de detección
            }
            logger.info(f"Binaural Detected: L={freq_l:.2f}Hz, R={freq_r:.2f}Hz, Beat={diff:.2f}Hz")
            
        return report
