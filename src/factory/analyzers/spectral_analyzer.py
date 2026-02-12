"""
Spectral Analyzer for hypnotherapy audio.
Analyzes frequency content, detects existing enhancements, generates reports.
"""

import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
import json
import logging

logger = logging.getLogger(__name__)

try:
    import librosa
    from scipy import signal
    from scipy.io import wavfile
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    logger.warning("librosa not available. Install with: pip install librosa")


class SpectralAnalyzer:
    """
    Comprehensive spectral analysis for hypnotherapy audio.
    
    Detects:
    - Frequency bands distribution
    - Binaural beats
    - Solfeggio frequencies
    - Voice characteristics
    - Stereo field properties
    """
    
    # Solfeggio frequencies to detect
    SOLFEGGIO_FREQUENCIES = {
        174: "Pain reduction",
        285: "Tissue healing",
        396: "Liberation from fear",
        417: "Facilitating change",
        528: "Love/DNA repair",
        639: "Connection/relationships",
        741: "Awakening intuition",
        852: "Spiritual order",
        963: "Divine consciousness",
    }
    
    # Brain wave ranges for binaural detection
    BRAIN_WAVES = {
        "delta": (0.5, 4, "Deep sleep, healing"),
        "theta": (4, 8, "Meditation, trance"),
        "alpha": (8, 13, "Relaxation, creativity"),
        "beta": (13, 30, "Focus, alertness"),
        "gamma": (30, 100, "Higher cognition"),
    }
    
    FREQUENCY_BANDS = {
        "sub_bass": (20, 60),
        "bass": (60, 250),
        "low_mid": (250, 500),
        "mid": (500, 2000),
        "high_mid": (2000, 4000),
        "high": (4000, 12000),
        "air": (12000, 20000),
    }
    
    def __init__(self):
        if not LIBROSA_AVAILABLE:
            raise ImportError("librosa is required for spectral analysis")
    
    def analyze(
        self,
        audio_path: str,
        save_report: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive spectral analysis.
        
        Args:
            audio_path: Path to audio file
            save_report: Optional path to save JSON report
            
        Returns:
            Dict with all analysis results
        """
        audio_path = Path(audio_path)
        
        # Load audio
        y, sr = librosa.load(str(audio_path), sr=None, mono=False)
        
        # Handle stereo/mono
        if len(y.shape) > 1:
            y_left = y[0]
            y_right = y[1]
            y_mono = librosa.to_mono(y)
            is_stereo = True
        else:
            y_mono = y
            y_left = y_right = y
            is_stereo = False
        
        duration = librosa.get_duration(y=y_mono, sr=sr)
        
        report = {
            "file": str(audio_path),
            "duration_seconds": duration,
            "sample_rate": sr,
            "is_stereo": is_stereo,
        }
        
        # Basic stats
        report["levels"] = self._analyze_levels(y_mono)
        
        # Frequency bands
        report["frequency_bands"] = self._analyze_bands(y_mono, sr)
        
        # Binaural detection
        if is_stereo:
            report["binaural"] = self._detect_binaural(y_left, y_right, sr)
            report["stereo"] = self._analyze_stereo(y_left, y_right, sr)
        
        # Solfeggio detection
        report["solfeggio"] = self._detect_solfeggio(y_mono, sr)
        
        # Voice analysis
        report["voice"] = self._analyze_voice(y_mono, sr)
        
        # Pause analysis
        report["pauses"] = self._analyze_pauses(y_mono, sr)
        
        # Save report if requested
        if save_report:
            with open(save_report, 'w') as f:
                json.dump(report, f, indent=2, default=str)
        
        return report
    
    def _analyze_levels(self, y: np.ndarray) -> Dict[str, float]:
        """Analyze audio levels."""
        rms = np.sqrt(np.mean(y**2))
        peak = np.max(np.abs(y))
        
        return {
            "rms_db": float(20 * np.log10(rms + 1e-10)),
            "peak_db": float(20 * np.log10(peak + 1e-10)),
            "dynamic_range_db": float(20 * np.log10(peak / (rms + 1e-10))),
            "crest_factor": float(peak / (rms + 1e-10)),
        }
    
    def _analyze_bands(self, y: np.ndarray, sr: int) -> Dict[str, float]:
        """Analyze energy distribution across frequency bands."""
        D = librosa.stft(y)
        S = np.abs(D)**2
        freqs = librosa.fft_frequencies(sr=sr)
        
        total_energy = np.sum(S)
        band_energy = {}
        
        for band_name, (low, high) in self.FREQUENCY_BANDS.items():
            mask = (freqs >= low) & (freqs < high)
            energy = np.sum(S[mask])
            band_energy[band_name] = float(energy / total_energy * 100)
        
        return band_energy
    
    def _detect_binaural(
        self,
        y_left: np.ndarray,
        y_right: np.ndarray,
        sr: int
    ) -> Dict[str, Any]:
        """Detect binaural beats in stereo audio."""
        # Analyze low frequency differences between channels
        window_size = sr * 30  # 30 second windows
        binaural_patterns = []
        
        for start in range(0, min(len(y_left), sr * 300), window_size):
            end = min(start + window_size, len(y_left))
            
            left_fft = np.abs(np.fft.rfft(y_left[start:end]))
            right_fft = np.abs(np.fft.rfft(y_right[start:end]))
            freqs = np.fft.rfftfreq(end - start, 1/sr)
            
            # Focus on carrier frequency range (100-400 Hz)
            mask = (freqs > 100) & (freqs < 400)
            
            if np.sum(mask) > 0:
                left_peak_idx = np.argmax(left_fft[mask])
                right_peak_idx = np.argmax(right_fft[mask])
                
                left_freq = freqs[mask][left_peak_idx]
                right_freq = freqs[mask][right_peak_idx]
                
                diff = abs(left_freq - right_freq)
                if 0.5 < diff < 40:
                    binaural_patterns.append({
                        "left_hz": float(left_freq),
                        "right_hz": float(right_freq),
                        "beat_hz": float(diff),
                    })
        
        if binaural_patterns:
            avg_beat = np.mean([p["beat_hz"] for p in binaural_patterns])
            wave_type = self._classify_brain_wave(avg_beat)
            
            return {
                "detected": True,
                "patterns_count": len(binaural_patterns),
                "average_beat_hz": float(avg_beat),
                "brain_wave_type": wave_type,
            }
        
        return {"detected": False}
    
    def _classify_brain_wave(self, freq: float) -> str:
        """Classify frequency into brain wave type."""
        for wave_name, (low, high, desc) in self.BRAIN_WAVES.items():
            if low <= freq < high:
                return f"{wave_name.upper()} ({desc})"
        return "UNKNOWN"
    
    def _analyze_stereo(
        self,
        y_left: np.ndarray,
        y_right: np.ndarray,
        sr: int
    ) -> Dict[str, float]:
        """Analyze stereo field properties."""
        # Correlation
        min_len = min(len(y_left), len(y_right))
        correlation = np.corrcoef(y_left[:min_len], y_right[:min_len])[0, 1]
        
        # Level balance
        left_rms = np.sqrt(np.mean(y_left**2))
        right_rms = np.sqrt(np.mean(y_right**2))
        balance = (right_rms - left_rms) / (right_rms + left_rms + 1e-10)
        
        return {
            "correlation": float(correlation),
            "balance": float(balance),
            "width_score": float(1 - abs(correlation)),
        }
    
    def _detect_solfeggio(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Detect Solfeggio frequencies in audio."""
        fft = np.abs(np.fft.rfft(y))
        freqs = np.fft.rfftfreq(len(y), 1/sr)
        
        # Normalize
        fft_norm = fft / np.max(fft)
        
        detected = {}
        for freq, desc in self.SOLFEGGIO_FREQUENCIES.items():
            # Look for peak around this frequency (±5 Hz tolerance)
            mask = (freqs >= freq - 5) & (freqs <= freq + 5)
            if np.sum(mask) > 0:
                peak_magnitude = np.max(fft_norm[mask])
                if peak_magnitude > 0.01:  # 1% threshold
                    detected[str(freq)] = {
                        "description": desc,
                        "magnitude": float(peak_magnitude * 100),
                    }
        
        return {
            "detected_count": len(detected),
            "frequencies": detected,
        }
    
    def _analyze_voice(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Analyze voice characteristics."""
        # Pitch detection
        f0, voiced, _ = librosa.pyin(
            y, fmin=50, fmax=400, sr=sr, hop_length=512
        )
        
        valid_f0 = f0[~np.isnan(f0)]
        
        if len(valid_f0) > 0:
            voice_ratio = len(valid_f0) / len(f0) * 100
            
            return {
                "detected": True,
                "voice_percentage": float(voice_ratio),
                "f0_mean_hz": float(np.mean(valid_f0)),
                "f0_min_hz": float(np.min(valid_f0)),
                "f0_max_hz": float(np.max(valid_f0)),
                "f0_std_hz": float(np.std(valid_f0)),
                "voice_type": self._classify_voice(np.mean(valid_f0)),
            }
        
        return {"detected": False}
    
    def _classify_voice(self, f0: float) -> str:
        """Classify voice type based on F0."""
        if f0 < 130:
            return "Deep male (optimal for hypnosis)"
        elif f0 < 180:
            return "Male"
        elif f0 < 220:
            return "High male / Low female"
        else:
            return "Female"
    
    def _analyze_pauses(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Analyze pause structure in audio."""
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
        threshold = np.percentile(rms, 10)
        
        is_pause = rms < threshold
        pause_durations = []
        
        in_pause = False
        pause_start = 0
        
        for i, p in enumerate(is_pause):
            if p and not in_pause:
                in_pause = True
                pause_start = i
            elif not p and in_pause:
                in_pause = False
                duration = (i - pause_start) * 512 / sr
                if duration > 0.3:  # Only count pauses > 0.3s
                    pause_durations.append(duration)
        
        if pause_durations:
            return {
                "count": len(pause_durations),
                "mean_duration_s": float(np.mean(pause_durations)),
                "max_duration_s": float(np.max(pause_durations)),
                "total_pause_time_s": float(np.sum(pause_durations)),
            }
        
        return {"count": 0}


def analyze_audio(audio_path: str, save_report: Optional[str] = None) -> Dict[str, Any]:
    """Quick function to analyze audio."""
    analyzer = SpectralAnalyzer()
    return analyzer.analyze(audio_path, save_report)
