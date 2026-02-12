"""
VOICE ENGINE v2 - HYPNO MASTER CHAIN
Cadena de mastering final para voz hipnótica.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import numpy as np
import logging
from scipy import signal

logger = logging.getLogger("HypnoMaster")

SAMPLE_RATE = 48000


class HypnoMasterChain:
    """
    Cadena de mastering fija para audio hipnótico.
    
    Cadena:
    1. HPF inicial (Rumble removal)
    2. Glue (Gate) -> Limpieza antes de compresión
    3. De-esser suave
    4. Tilt EQ (sube graves/medios, baja agudos)
    5. Compresión lenta
    6. Saturación mínima
    7. LPF final (5.2-6.0 kHz)
    8. Limiter seguro
    9. Normalización a target LUFS
    """
    
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
    
    def process(
        self,
        audio: np.ndarray,
        lpf_final_hz: float = 5500.0,
        hpf_start_hz: float = 80.0,
        target_lufs: float = -18.0,
        compression_attack_ms: float = 50.0,
        compression_release_ms: float = 500.0,
        gate_threshold_db: float = -100.0, # Default OFF
        gate_release_ms: float = 200.0
    ) -> np.ndarray:
        """
        Aplica la cadena de mastering completa.
        
        Args:
            audio: Audio final mezclado.
            lpf_final_hz: Frecuencia de corte del LPF final.
            hpf_start_hz: Frecuencia de corte del HPF inicial (para rumble).
            target_lufs: Nivel objetivo (aprox).
            compression_attack_ms: Attack del compresor.
            compression_release_ms: Release del compresor.
            gate_threshold_db: Umbral del Noise Gate.
            gate_release_ms: Release del Noise Gate.
            
        Returns:
            Audio masterizado.
        """
        logger.info(f"🎛️ Hypno Master: HPF={hpf_start_hz}Hz, LPF={lpf_final_hz}Hz, Gate={gate_threshold_db}dB/{gate_release_ms}ms")
        
        result = audio.copy()
        
        # 0. HPF inicial (Rumble removal) - CRITICAL for "buzz/hum"
        if hpf_start_hz > 20:
            result = self._highpass(result, hpf_start_hz)
        
        # 1. Noise Gate (Antes de comp)
        result = self._gate(result, threshold_db=gate_threshold_db, release_ms=gate_release_ms)
        
        # 2. De-esser suave
        result = self._deesser(result)
        
        # 3. Tilt EQ
        result = self._tilt_eq(result)
        
        # 4. Compresión lenta
        result = self._compress(result, compression_attack_ms, compression_release_ms)
        
        # 5. Saturación mínima
        result = self._saturate(result)
        
        # 6. LPF final
        result = self._lowpass(result, lpf_final_hz)
        
        # 7. Limiter
        result = self._limit(result)
        
        # 8. Normalización
        result = self._normalize(result, target_lufs)
        
        return result
    
    def _highpass(self, audio: np.ndarray, cutoff: float) -> np.ndarray:
        """HPF Butterworth orden 2 para limpiar graves."""
        try:
            sos = signal.butter(2, cutoff, 'hp', fs=self.sample_rate, output='sos')
            return signal.sosfilt(sos, audio)
        except Exception as e:
            logger.warning(f"⚠️ Error en HPF: {e}. Saltando filtro.")
            return audio

    def _lowpass(self, audio: np.ndarray, cutoff: float) -> np.ndarray:
        """LPF final Butterworth orden 4."""
        try:
            sos = signal.butter(4, cutoff, 'lp', fs=self.sample_rate, output='sos')
            return signal.sosfilt(sos, audio)
        except Exception as e:
            logger.warning(f"⚠️ Error en LPF: {e}. Saltando filtro.")
            return audio
    
    def _deesser(
        self, 
        audio: np.ndarray,
        freq_range: tuple = (4000, 8000),
        threshold_db: float = -18,
        reduction_db: float = -4
    ) -> np.ndarray:
        """De-esser suave."""
        sos_bp = signal.butter(2, freq_range, 'bandpass', fs=self.sample_rate, output='sos')
        sibilant_band = signal.sosfilt(sos_bp, audio)
        
        envelope = np.abs(sibilant_band)
        sos_env = signal.butter(1, 50, 'lp', fs=self.sample_rate, output='sos')
        envelope = signal.sosfilt(sos_env, envelope)
        
        threshold_linear = 10 ** (threshold_db / 20)
        reduction_linear = 10 ** (reduction_db / 20)
        
        gain = np.ones_like(audio)
        mask = envelope > threshold_linear
        
        if np.any(mask):
            overshoot = envelope[mask] / threshold_linear
            gain[mask] = np.clip(1.0 / overshoot, reduction_linear, 1.0)
        
        return audio - sibilant_band * (1 - gain)
    
    def _tilt_eq(
        self, 
        audio: np.ndarray,
        low_boost_db: float = 2.0,
        low_freq: float = 500.0,
        high_cut_db: float = -3.0,
        high_freq: float = 5000.0
    ) -> np.ndarray:
        """Tilt EQ: sube graves/medios, baja agudos."""
        # Boost low/mids
        sos_low = signal.butter(1, low_freq, 'lp', fs=self.sample_rate, output='sos')
        low_band = signal.sosfilt(sos_low, audio)
        
        # Cut highs
        sos_high = signal.butter(1, high_freq, 'hp', fs=self.sample_rate, output='sos')
        high_band = signal.sosfilt(sos_high, audio)
        
        # Aplicar ganancias
        low_gain = 10 ** (low_boost_db / 20)
        high_gain = 10 ** (high_cut_db / 20)
        
        # Reconstruir: original - bandas + bandas ajustadas
        mid_band = audio - low_band - high_band
        result = mid_band + (low_band * low_gain) + (high_band * high_gain)
        
        return result
    
    def _compress(
        self, 
        audio: np.ndarray,
        attack_ms: float,
        release_ms: float,
        threshold_db: float = -20,
        ratio: float = 2.5
    ) -> np.ndarray:
        """Compresión lenta y transparente."""
        # Envelope follower
        envelope = np.abs(audio)
        
        attack_coef = np.exp(-1.0 / (attack_ms * self.sample_rate / 1000.0))
        release_coef = np.exp(-1.0 / (release_ms * self.sample_rate / 1000.0))
        
        smoothed = np.zeros_like(envelope)
        current = 0.0
        
        for i in range(len(envelope)):
            if envelope[i] > current:
                current = attack_coef * current + (1 - attack_coef) * envelope[i]
            else:
                current = release_coef * current + (1 - release_coef) * envelope[i]
            smoothed[i] = current
        
        # Gain reduction
        threshold_linear = 10 ** (threshold_db / 20)
        gain = np.ones_like(audio)
        
        above = smoothed > threshold_linear
        if np.any(above):
            overshoot_db = 20 * np.log10(smoothed[above] / threshold_linear + 1e-10)
            gain_reduction_db = overshoot_db * (1 - 1/ratio)
            gain[above] = 10 ** (-gain_reduction_db / 20)
        
        # Makeup gain simple
        avg_gain = np.mean(gain)
        makeup = 1.0 / (avg_gain + 0.5)  # Compensación parcial
        
        return audio * gain * makeup
    
    def _saturate(
        self, 
        audio: np.ndarray,
        drive: float = 0.1
    ) -> np.ndarray:
        """Saturación mínima para calidez analógica."""
        # Soft clipping con tanh
        return np.tanh(audio * (1 + drive)) / (1 + drive * 0.5)
    
    def _limit(
        self, 
        audio: np.ndarray,
        ceiling_db: float = -1.0
    ) -> np.ndarray:
        """Limiter de picos seguro."""
        ceiling = 10 ** (ceiling_db / 20)
        
        # Lookahead simple: detectar picos
        peak = np.max(np.abs(audio))
        
        if peak > ceiling:
            # Reducción proporcional
            ratio = ceiling / peak
            return audio * ratio
        
        return audio
    
    def _normalize(
        self, 
        audio: np.ndarray,
        target_lufs: float
    ) -> np.ndarray:
        """Normaliza al nivel objetivo (aproximación RMS)."""
        # Calcular RMS actual
        rms = np.sqrt(np.mean(audio ** 2))
        
        if rms < 1e-10:
            return audio
        
        # Target RMS (aprox LUFS)
        target_rms = 10 ** (target_lufs / 20)
        
        # Ganancia
        gain = target_rms / rms
        gain = min(gain, 3.0)  # Cap para evitar amplificación extrema
        
        result = audio * gain
        
        # Clip final de seguridad
        return np.clip(result, -0.98, 0.98)

    def _gate(
        self,
        audio: np.ndarray,
        threshold_db: float = -60.0,
        release_ms: float = 200.0
    ) -> np.ndarray:
        """Puerta de ruido simple con Release simulado."""
        if threshold_db <= -100:
            return audio
            
        # Envelope follower
        envelope = np.abs(audio)
        threshold_linear = 10 ** (threshold_db / 20)
        
        # Release simulation (simple recursive decay for envelope smoothing)
        # Esto evita que corte "en seco" y da el "tono envolvente" (fade out)
        release_coef = np.exp(-1.0 / (release_ms * self.sample_rate / 1000.0))
        
        smoothed_env = np.zeros_like(envelope)
        current = 0.0
        
        # Aplicamos suavizado solo a la bajada (release) para el gate
        for i in range(len(envelope)):
            if envelope[i] > current:
                current = envelope[i] # Instant attack
            else:
                current = release_coef * current + (1 - release_coef) * envelope[i]
            smoothed_env[i] = current
            
        # Calcular ganancia basada en el envelope suavizado
        gain = np.ones_like(audio)
        
        # Vectorized soft-kneeish expansion
        # Si smoothed_env < threshold, atenuar.
        # Cuanto más bajo, más atenúa (ratio 2:1 o mayor)
        
        mask = smoothed_env < threshold_linear
        safe_env = np.maximum(smoothed_env, 1e-9)
        
        # Expansión cuadrática suave debajo del umbral
        gain[mask] = (safe_env[mask] / threshold_linear) ** 2.0
        
        return audio * gain
    
    def mix_layers(
        self,
        voice_main: np.ndarray,
        voice_sub: np.ndarray,
        breath_layer: np.ndarray
    ) -> np.ndarray:
        """
        Mezcla las tres capas en una sola señal.
        """
        # Alinear longitudes
        max_len = max(len(voice_main), len(voice_sub), len(breath_layer))
        
        def pad_to_length(arr: np.ndarray, length: int) -> np.ndarray:
            if len(arr) < length:
                return np.pad(arr, (0, length - len(arr)))
            return arr[:length]
        
        main = pad_to_length(voice_main, max_len)
        sub = pad_to_length(voice_sub, max_len)
        breath = pad_to_length(breath_layer, max_len)
        
        # Mezclar
        mixed = main + sub + breath
        
        logger.info(f"✅ Capas mezcladas: {max_len/self.sample_rate:.2f}s")
        
        return mixed
