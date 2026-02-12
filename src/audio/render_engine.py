"""
REALITY ENGINE - RENDER ENGINE
Motor de mezcla y masterización de audio.
Toma un MixPlan y genera el audio final WAV.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import soundfile as sf
import math
import logging
import os
import scipy.signal
from typing import List, Optional

# Si contracts.py no se puede importar directamente por "src" issues en scripts directos,
# asumimos compatibilidad de dicts, pero intentaremos importar si se ejecuta como módulo.
try:
    from src.core.contracts import MixPlan, TrackSpec, MasteringSpec
except ImportError:
    # Fallback o mocks para desarrollo aislado si es necesario
    pass

from src.audio.frequency_generator import generate_sine, generate_binaural, generate_isochronic

logger = logging.getLogger("RenderEngine")
logger.setLevel(logging.INFO)

SAMPLE_RATE = 48000
DTYPE = np.float32

class RenderEngine:
    def __init__(self):
        pass

    def render_mix(self, mix_plan: 'MixPlan', total_duration_sec: float) -> np.ndarray:
        """
        Renderiza un MixPlan completo a un buffer estéreo.
        
        Args:
            mix_plan: Objeto MixPlan con tracks y specs de mastering.
            total_duration_sec: Duración total del render.
            
        Returns:
            np.ndarray: Audio final [samples, 2] (Stereo).
        """
        num_samples = int(SAMPLE_RATE * total_duration_sec)
        # Buffer acumulador estéreo (iniciado en silencio)
        master_bus = np.zeros((num_samples, 2), dtype=DTYPE)
        
        logger.info(f"Iniciando render. Duración: {total_duration_sec}s. Tracks: {len(mix_plan.tracks)}")
        
        # 1. Mezcla de Tracks
        for track in mix_plan.tracks:
            self._process_track_into_bus(track, master_bus, total_duration_sec)
            
        # 2. Cadena de Mastering
        final_mix = self._apply_mastering(master_bus, mix_plan.mastering)
        
        return final_mix

    def export_wav(self, audio: np.ndarray, file_path: str):
        """Exporta el array a disco en formato IEEE Float."""
        sf.write(file_path, audio, SAMPLE_RATE, subtype='FLOAT')
        logger.info(f"Guardado WAV: {file_path}")

    def _process_track_into_bus(self, track: 'TrackSpec', bus: np.ndarray, total_sec: float):
        """Genera el audio de un track y lo suma al bus principal."""
        
        # Calcular inserción
        start_sample = int((track.start_ms / 1000.0) * SAMPLE_RATE)
        if start_sample >= bus.shape[0]:
            logger.warning(f"Track comienza fuera de rango: {track.start_ms}ms")
            return

        # Generar fuente
        # NOTA: Aquí simplificamos para Generadores. 
        # Si es 'file', implementaremos loading después.
        # Si es 'gen:sine:440', parseamos.
        
        source = self._generate_source(track.source_ref, total_sec, track.loop)
        
        if source is None:
            return
            
        # Aplicar Gain (dB -> Linear)
        # 10^(db/20)
        gain_linear = 10.0 ** (track.gain_db / 20.0)
        source = source * gain_linear
        
        # Aplicar Panning
        # Pan: -1.0 (L) a 1.0 (R). Constant Power Law.
        # L = cos((pan + 1) * pi / 4)
        # R = sin((pan + 1) * pi / 4)
        pan_clipped = max(-1.0, min(1.0, track.pan))
        angle = (pan_clipped + 1.0) * (np.pi / 4.0)
        gain_l = np.cos(angle)
        gain_r = np.sin(angle)
        
        # Asegurar fuente estéreo
        if source.ndim == 1:
            # Mono a Stereo Panning
            # source_l = source * gain_l
            # source_r = source * gain_r
            # stack
            track_stereo = np.column_stack((source * gain_l, source * gain_r))
        else:
            # Stereo nativo (e.g. binaural) -> Balance Panner o Dual Mono?
            # Asumimos Balance Panner simple
            track_stereo = np.empty_like(source)
            track_stereo[:, 0] = source[:, 0] * gain_l
            track_stereo[:, 1] = source[:, 1] * gain_r
            
        # Sumar al bus
        # Hay que manejar longitudes.
        end_sample = start_sample + track_stereo.shape[0]
        
        # Clip al tamaño del bus
        bus_len = bus.shape[0]
        
        if end_sample > bus_len:
            # Recortar track
            valid_len = bus_len - start_sample
            track_stereo = track_stereo[:valid_len]
            end_sample = bus_len
            
        bus[start_sample:end_sample] += track_stereo

    def _generate_source(self, source_ref: str, total_duration: float, loop: bool) -> Optional[np.ndarray]:
        """
        Parsea source_ref y llama al generador correspondiente.
        Soporta:
        - gen:sine:<hz>
        - gen:binaural:<carrier>:<beat>
        - gen:silence
        """
        parts = source_ref.split(':')
        
        if parts[0] == 'file':
            # file:path/to/file.wav
            path = source_ref[5:] # Remove 'file:' prefix
            return self._load_file_source(path, total_duration, loop)
            
        if parts[0] != 'gen':
            logger.warning(f"Source type desconocido: {parts[0]}")
            return None
            
        gen_type = parts[1]
        
        if gen_type == 'sine':
            hz = float(parts[2])
            # Por defecto generamos duración total si no loop, o handling de loop
            # Simplificación: Generamos duración completa del track requerida (hacky)
            # Idealmente TrackSpec tendría duration.
            # En Contracts v1.1.4 TrackSpec NO tiene duración explícita salvo loop implícito.
            # Asumiremos duración total del render para generadores continuos por ahora.
            return generate_sine(hz, total_duration)
            
        elif gen_type == 'binaural':
            carrier = float(parts[2])
            beat = float(parts[3])
            return generate_binaural(carrier, beat, total_duration)
            
        return None

    def _apply_mastering(self, mix: np.ndarray, spec: 'MasteringSpec') -> np.ndarray:
        """
        Normalización y Limitación.
        Implementación simple: Peak Normalization a -1 dBTP (o equivalentes dBFS aquí).
        """
        # 1. Medir Peak actual
        max_val = np.max(np.abs(mix))
        if max_val == 0:
            return mix
            
        current_peak_db = 20 * np.log10(max_val)
        target_peak_db = spec.true_peak_db # e.g. -1.0
        
        # 2. Calcular Gain necesario
        # Si estamos por encima del target, bajamos. Si estamos muy abajo, subimos (Normalize).
        # Diff = Target - Current
        # NewGain = 10^(Diff/20)
        
        delta_db = target_peak_db - current_peak_db
        gain_factor = 10.0 ** (delta_db / 20.0)
        
        logger.info(f"Mastering: Peak {current_peak_db:.2f}dB -> Target {target_peak_db}dB (Gain {delta_db:.2f}dB)")
        
        mastered = mix * gain_factor
        
        # 3. Fade In / Out
        # spec.fade_in_sec
        fade_in_samples = int(spec.fade_in_sec * SAMPLE_RATE)
        fade_out_samples = int(spec.fade_out_sec * SAMPLE_RATE)
        n_samples = mix.shape[0]
        
        # Fade In
        if fade_in_samples > 0:
            # Linear ramp 0 to 1
            ramp = np.linspace(0.0, 1.0, fade_in_samples, dtype=DTYPE)
            # Broadcasting para stereo
            mastered[:fade_in_samples, :] *= ramp[:, np.newaxis]
            
        # Fade Out
        if fade_out_samples > 0 and n_samples > fade_out_samples:
            start_fade = n_samples - fade_out_samples
            ramp = np.linspace(1.0, 0.0, fade_out_samples, dtype=DTYPE)
            mastered[start_fade:, :] *= ramp[:, np.newaxis]
            
        return mastered

    def _load_file_source(self, path: str, total_duration: float, loop: bool) -> Optional[np.ndarray]:
        """Carga un archivo de audio, resampleando si es necesario."""
        
        if os.path.isabs(path):
            logger.warning(f"Ruta absoluta no permitida por seguridad: {path}")
            return None
            
        if not os.path.exists(path):
            logger.error(f"Archivo no encontrado: {path}")
            return None
            
        try:
            # Load
            data, sr = sf.read(path, dtype=DTYPE)
            
            # Resample
            if sr != SAMPLE_RATE:
                dur_sec = len(data) / sr
                new_samples = int(dur_sec * SAMPLE_RATE)
                # scipy.signal.resample usa Fourier method
                data = scipy.signal.resample(data, new_samples)
                
            # Loop (Si se solicita)
            if loop:
                target_samples = int(total_duration * SAMPLE_RATE)
                if len(data) < target_samples:
                    tiles = int(np.ceil(target_samples / len(data)))
                    data = np.tile(data, (tiles, 1) if data.ndim > 1 else tiles)
                    # Trim excess
                    data = data[:target_samples]
                    
            return data
            
        except Exception as e:
            logger.error(f"Error cargando audio {path}: {e}")
            return None
