"""
Layer Mixer for combining audio components.
Mixes separated vocals, music, and generated frequency layers.
"""

import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from scipy.io import wavfile
import logging

logger = logging.getLogger(__name__)


class LayerMixer:
    """
    Mixes multiple audio layers with individual gain controls.
    
    Typical layers:
    - vocals: Separated voice track
    - accompaniment: Music/background
    - binaural: Binaural beats
    - solfeggio: Solfeggio frequencies
    - isochronic: Pulsed tones
    - breath: Breath texture
    """
    
    DEFAULT_GAINS = {
        "vocals": 0.85,
        "accompaniment": 0.70,
        "binaural": 0.50,
        "solfeggio": 0.40,
        "isochronic": 0.30,
        "breath": 0.35,
    }
    
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
    
    def load_audio(self, path: Path) -> Tuple[np.ndarray, int]:
        """Load audio file as numpy array."""
        sr, audio = wavfile.read(str(path))
        
        # Convert to float
        if audio.dtype == np.int16:
            audio = audio.astype(np.float32) / 32767.0
        elif audio.dtype == np.int32:
            audio = audio.astype(np.float32) / 2147483647.0
        
        # Ensure stereo
        if len(audio.shape) == 1:
            audio = np.column_stack([audio, audio])
        
        return audio, sr
    
    def mix_layers(
        self,
        layers: Dict[str, Path],
        gains: Optional[Dict[str, float]] = None,
        stereo_width: float = 1.0
    ) -> np.ndarray:
        """
        Mix multiple audio layers with individual gains.
        
        Args:
            layers: Dict mapping layer names to file paths
            gains: Dict of gain values per layer (0.0-1.0)
            stereo_width: Stereo widening factor (1.0 = no change)
            
        Returns:
            Mixed stereo audio as numpy array
        """
        if gains is None:
            gains = self.DEFAULT_GAINS.copy()
        
        # Load all layers
        loaded = {}
        max_length = 0
        target_sr = self.sample_rate
        
        for name, path in layers.items():
            if path.exists():
                audio, sr = self.load_audio(path)
                loaded[name] = audio
                max_length = max(max_length, len(audio))
                target_sr = sr
        
        if not loaded:
            raise ValueError("No valid audio layers to mix")
        
        # Pad all to same length
        for name in loaded:
            if len(loaded[name]) < max_length:
                padding = np.zeros((max_length - len(loaded[name]), 2))
                loaded[name] = np.vstack([loaded[name], padding])
        
        # Mix with gains
        mixed = np.zeros((max_length, 2))
        
        for name, audio in loaded.items():
            gain = gains.get(name, 0.5)
            mixed += audio * gain
        
        # Apply stereo widening if requested
        if stereo_width != 1.0:
            mixed = self._widen_stereo(mixed, stereo_width)
        
        # Soft clip to prevent clipping
        mixed = self._soft_clip(mixed, 0.95)
        
        return mixed
    
    def _widen_stereo(
        self,
        audio: np.ndarray,
        width: float
    ) -> np.ndarray:
        """Apply stereo widening using Mid/Side processing."""
        mid = (audio[:, 0] + audio[:, 1]) / 2
        side = (audio[:, 0] - audio[:, 1]) / 2
        
        side_widened = side * width
        
        left = mid + side_widened
        right = mid - side_widened
        
        return np.column_stack([left, right])
    
    def _soft_clip(
        self,
        audio: np.ndarray,
        threshold: float = 0.95
    ) -> np.ndarray:
        """Apply soft saturation to prevent harsh clipping."""
        mask = np.abs(audio) > threshold
        audio[mask] = threshold * np.tanh(audio[mask] / threshold)
        return audio
    
    def normalize(
        self,
        audio: np.ndarray,
        target_peak: float = -3.0,
        target_lufs: Optional[float] = None
    ) -> np.ndarray:
        """
        Normalize audio to target level.
        
        Args:
            audio: Input audio
            target_peak: Target peak in dB (e.g., -3.0)
            target_lufs: Optional target LUFS (approximate)
            
        Returns:
            Normalized audio
        """
        current_peak = np.max(np.abs(audio))
        target_linear = 10 ** (target_peak / 20)
        
        if current_peak > 0:
            audio = audio * (target_linear / current_peak)
        
        return audio
    
    def save(
        self,
        audio: np.ndarray,
        path: Path,
        sample_rate: Optional[int] = None
    ):
        """Save audio to file."""
        sr = sample_rate or self.sample_rate
        audio_int16 = (audio * 32767).astype(np.int16)
        wavfile.write(str(path), sr, audio_int16)


def mix_project_layers(
    project_path: Path,
    gains: Optional[Dict[str, float]] = None,
    output_name: str = "mixed.wav"
) -> Path:
    """
    Mix all layers in a project.
    
    Args:
        project_path: Path to project directory
        gains: Optional custom gains
        output_name: Output filename
        
    Returns:
        Path to mixed audio file
    """
    mixer = LayerMixer()
    
    # Collect all available layers
    layers = {}
    
    # Separated tracks
    separated = project_path / "separated"
    if (separated / "vocals.wav").exists():
        layers["vocals"] = separated / "vocals.wav"
    if (separated / "no_vocals.wav").exists():
        layers["accompaniment"] = separated / "no_vocals.wav"
    
    # Generated layers
    layer_dir = project_path / "layers"
    for layer_file in layer_dir.glob("*.wav"):
        name = layer_file.stem
        layers[name] = layer_file
    
    # Mix
    mixed = mixer.mix_layers(layers, gains)
    mixed = mixer.normalize(mixed, target_peak=-3.0)
    
    # Save
    output_path = project_path / "enhanced" / "drafts" / output_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    mixer.save(mixed, output_path)
    
    return output_path
