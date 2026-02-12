"""
REALITY ENGINE - FREQUENCY GENERATOR
Motor matemático de precisión para generación de ondas sonoras terapéuticas.
Estándar: 48kHz / 32-bit Float / Determinista.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging

# Configuración de Logging
logger = logging.getLogger("FrequencyGenerator")
logger.setLevel(logging.INFO)

# Constantes Físicas
SAMPLE_RATE = 48000
DTYPE = np.float32

def generate_sine(hz: float, duration_sec: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """
    Genera una onda senoidal pura (Mono).
    
    Args:
        hz (float): Frecuencia en Hertz.
        duration_sec (float): Duración en segundos.
        sr (int): Tasa de muestreo (default 48000).
        
    Returns:
        np.ndarray: Array 1D de float32 con la señal.
    """
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False, dtype=DTYPE)
    # 2 * pi * f * t
    audio = np.sin(2 * np.pi * hz * t, dtype=DTYPE)
    return audio

def generate_binaural(
    carrier_hz: float, 
    beat_hz: float, 
    duration_sec: float, 
    sr: int = SAMPLE_RATE
) -> np.ndarray:
    """
    Genera un beat binaural puro (Estéreo).
    Canal Izquierdo (L): Carrier
    Canal Derecho (R): Carrier + Beat
    
    Args:
        carrier_hz (float): Frecuencia base.
        beat_hz (float): Diferencia de frecuencia deseada (el beat).
        duration_sec (float): Duración.
        sr (int): Sample rate.
        
    Returns:
        np.ndarray: Array 2D [muestras, 2] (stereo).
    """
    freq_l = carrier_hz
    freq_r = carrier_hz + beat_hz
    
    # Generar canales independientes
    wave_l = generate_sine(freq_l, duration_sec, sr)
    wave_r = generate_sine(freq_r, duration_sec, sr)
    
    # Stack en estéreo (Axis 1 es canales)
    # [N] -> [N, 1] -> Concatenate -> [N, 2]
    stereo = np.column_stack((wave_l, wave_r))
    
    # Normalizamos amplitud conjunta (opcional, pero buena práctica para evitar clipping al sumar teóricamente,
    # aunque en binaural puro van a oídos distintos). Aquí retornamos a escala completa -1.0 a 1.0 por canal.
    return stereo

def generate_isochronic(
    carrier_hz: float, 
    pulse_hz: float, 
    duration_sec: float, 
    depth: float = 1.0, 
    sr: int = SAMPLE_RATE
) -> np.ndarray:
    """
    Genera un tono isocrónico (Mono modulado).
    Onda portadora modulada en amplitud por una onda de pulso.
    
    Args:
        carrier_hz: Frecuencia del tono audible.
        pulse_hz: Frecuencia del pulso rítmico.
        duration_sec: Duración.
        depth: Profundidad de modulación (0.0 a 1.0). 1.0 = Silencio total entre pulsos.
        sr: Sample rate.
        
    Returns:
        np.ndarray: Array 1D float32.
    """
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False, dtype=DTYPE)
    
    # Carrier
    carrier = np.sin(2 * np.pi * carrier_hz * t, dtype=DTYPE)
    
    # Modulador (Onda cuadrada suavizada o Seno desplazado).
    # Para iscrónicos terapéuticos, un SineSquared o Sine desplazado es menos agresivo que Square puro.
    # Usaremos Sine desplazado para suavidad: (sin(pulse) + 1) / 2 -> Rango 0.0 a 1.0
    modulator = (np.sin(2 * np.pi * pulse_hz * t, dtype=DTYPE) + 1.0) / 2.0
    
    # Ajuste por profundidad:
    # Si depth < 1.0, el 'piso' de la modulación sube.
    # Floor = 1.0 - depth
    # Modulated = Floor + (modulator * depth)
    floor = 1.0 - depth
    final_modulator = floor + (modulator * depth)
    
    audio = carrier * final_modulator
    return audio
