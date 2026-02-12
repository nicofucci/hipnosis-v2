"""
Frequency Generator for hypnotherapy audio enhancement.
Generates binaural beats, Solfeggio tones, isochronic pulses, and breath textures.
"""

import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from scipy.io import wavfile
from dataclasses import dataclass
import json
import logging

logger = logging.getLogger(__name__)


@dataclass
class BinauralPhase:
    """Configuration for a binaural beat phase."""
    wave_type: str  # alpha, theta, delta, beta, gamma
    beat_hz: float
    duration_seconds: float
    carrier_hz: float = 200.0


@dataclass
class FrequencyPreset:
    """Complete frequency enhancement preset."""
    name: str
    description: str
    binaural_phases: List[BinauralPhase]
    solfeggio_frequencies: List[int]
    include_isochronic: bool = True
    include_breath: bool = True
    stereo_width: float = 1.4


class FrequencyGenerator:
    """
    Generates frequency layers for hypnotherapy audio enhancement.
    
    Supported layers:
    - Binaural beats (progressive or static)
    - Solfeggio frequencies (healing tones)
    - Isochronic tones (pulsed for non-headphone use)
    - Breath/resonance textures
    """
    
    # Standard brain wave frequencies
    BRAIN_WAVES = {
        "delta": 2.0,
        "theta": 6.0,
        "alpha": 10.0,
        "beta": 20.0,
        "gamma": 40.0,
    }
    
    # Solfeggio frequency amplitudes (relative)
    SOLFEGGIO_LEVELS = {
        174: -24,   # dB
        285: -24,
        396: -20,   # Liberation - prominent
        417: -22,
        528: -18,   # Love - most prominent
        639: -20,   # Connection
        741: -22,
        852: -24,
        963: -24,
    }
    
    # Preset configurations
    PRESETS = {
        "deep_trance": FrequencyPreset(
            name="Deep Trance",
            description="Progressive induction from Alpha to Delta",
            binaural_phases=[
                BinauralPhase("alpha", 10, 300),   # 5 min
                BinauralPhase("theta", 6, 600),    # 10 min
                BinauralPhase("delta", 2, 600),    # 10 min
            ],
            solfeggio_frequencies=[528, 396],
        ),
        "relaxation": FrequencyPreset(
            name="Relaxation",
            description="Gentle Alpha waves for relaxation",
            binaural_phases=[
                BinauralPhase("alpha", 10, 1800),
            ],
            solfeggio_frequencies=[528, 639],
        ),
        "deep_sleep": FrequencyPreset(
            name="Deep Sleep",
            description="Delta waves for deep sleep",
            binaural_phases=[
                BinauralPhase("theta", 6, 300),
                BinauralPhase("delta", 1.5, 1500),
            ],
            solfeggio_frequencies=[174, 285],
        ),
        "sexual_healing": FrequencyPreset(
            name="Sexual Healing",
            description="For sexual wellness and liberation",
            binaural_phases=[
                BinauralPhase("alpha", 10, 300),
                BinauralPhase("theta", 6, 600),
                BinauralPhase("delta", 2, 600),
            ],
            solfeggio_frequencies=[528, 396, 639],
        ),
        "manifestation": FrequencyPreset(
            name="Manifestation",
            description="Theta state for visualization and manifestation",
            binaural_phases=[
                BinauralPhase("alpha", 10, 300),
                BinauralPhase("theta", 7, 1200),
            ],
            solfeggio_frequencies=[528, 417, 963],
        ),
        "confidence": FrequencyPreset(
            name="Confidence Building",
            description="Alpha-Theta for confidence programming",
            binaural_phases=[
                BinauralPhase("alpha", 10, 600),
                BinauralPhase("theta", 6, 900),
            ],
            solfeggio_frequencies=[396, 417, 528],
        ),
    }
    
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
    
    def generate_sine(
        self,
        frequency: float,
        duration: float,
        amplitude: float = 0.1
    ) -> np.ndarray:
        """Generate a sine wave."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        return amplitude * np.sin(2 * np.pi * frequency * t)
    
    def generate_binaural_layer(
        self,
        phases: List[BinauralPhase],
        crossfade_seconds: float = 30.0
    ) -> np.ndarray:
        """
        Generate progressive binaural beats layer.
        
        Args:
            phases: List of binaural phases to generate
            crossfade_seconds: Duration of crossfade between phases
            
        Returns:
            Stereo numpy array with binaural beats
        """
        total_duration = sum(p.duration_seconds for p in phases)
        total_samples = int(self.sample_rate * total_duration)
        
        output = np.zeros((total_samples, 2))
        position = 0
        
        for i, phase in enumerate(phases):
            samples = int(self.sample_rate * phase.duration_seconds)
            t = np.linspace(0, phase.duration_seconds, samples, False)
            
            # Generate left and right channels with frequency difference
            left = 0.05 * np.sin(2 * np.pi * phase.carrier_hz * t)
            right = 0.05 * np.sin(2 * np.pi * (phase.carrier_hz + phase.beat_hz) * t)
            
            # Apply envelope for smooth transitions
            envelope = np.ones(samples)
            fade_samples = int(crossfade_seconds * self.sample_rate)
            
            if i > 0:  # Fade in
                envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
            if i < len(phases) - 1:  # Fade out
                envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
            
            output[position:position + samples, 0] = left * envelope
            output[position:position + samples, 1] = right * envelope
            position += samples
        
        # Overall fade in/out
        fade_samples = int(5 * self.sample_rate)
        output[:fade_samples] *= np.linspace(0, 1, fade_samples)[:, np.newaxis]
        output[-fade_samples:] *= np.linspace(1, 0, fade_samples)[:, np.newaxis]
        
        return output
    
    def generate_solfeggio_layer(
        self,
        frequencies: List[int],
        duration: float
    ) -> np.ndarray:
        """
        Generate Solfeggio frequencies layer.
        
        Args:
            frequencies: List of Solfeggio frequencies to include
            duration: Total duration in seconds
            
        Returns:
            Stereo numpy array with Solfeggio tones
        """
        samples = int(self.sample_rate * duration)
        output = np.zeros((samples, 2))
        
        for freq in frequencies:
            db = self.SOLFEGGIO_LEVELS.get(freq, -22)
            amplitude = 10 ** (db / 20)
            
            wave = self.generate_sine(freq, duration, amplitude)
            output[:, 0] += wave
            output[:, 1] += wave
        
        # Apply envelope
        fade_samples = int(10 * self.sample_rate)
        output[:fade_samples] *= np.linspace(0, 1, fade_samples)[:, np.newaxis]
        output[-fade_samples:] *= np.linspace(1, 0, fade_samples)[:, np.newaxis]
        
        return output
    
    def generate_isochronic_layer(
        self,
        pulse_rate: float,
        duration: float,
        carrier_hz: float = 200.0
    ) -> np.ndarray:
        """
        Generate isochronic tones (amplitude-modulated pulses).
        
        Args:
            pulse_rate: Pulses per second (Hz)
            duration: Total duration
            carrier_hz: Carrier frequency
            
        Returns:
            Stereo numpy array with isochronic tones
        """
        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        carrier = np.sin(2 * np.pi * carrier_hz * t)
        modulator = (np.sin(2 * np.pi * pulse_rate * t) + 1) / 2
        
        isochronic = carrier * modulator * 0.02
        
        output = np.zeros((samples, 2))
        output[:, 0] = isochronic
        output[:, 1] = isochronic
        
        # Fade
        fade_samples = int(5 * self.sample_rate)
        output[:fade_samples] *= np.linspace(0, 1, fade_samples)[:, np.newaxis]
        output[-fade_samples:] *= np.linspace(1, 0, fade_samples)[:, np.newaxis]
        
        return output
    
    def generate_breath_layer(
        self,
        duration: float,
        breaths_per_minute: float = 6.0
    ) -> np.ndarray:
        """
        Generate breath/resonance texture layer.
        
        Args:
            duration: Total duration
            breaths_per_minute: Breathing rate
            
        Returns:
            Stereo numpy array with breath texture
        """
        samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        breath_hz = breaths_per_minute / 60
        breath_envelope = (np.sin(2 * np.pi * breath_hz * t) + 1) / 2
        
        # Sub-bass rumble modulated by breath
        rumble = np.sin(2 * np.pi * 40 * t) * breath_envelope * 0.015
        
        output = np.zeros((samples, 2))
        output[:, 0] = rumble
        output[:, 1] = rumble
        
        # Long fade
        fade_samples = int(60 * self.sample_rate)
        if fade_samples < samples:
            output[:fade_samples] *= np.linspace(0, 1, fade_samples)[:, np.newaxis]
            output[-fade_samples:] *= np.linspace(1, 0, fade_samples)[:, np.newaxis]
        
        return output
    
    def generate_all_layers(
        self,
        preset_name: str,
        duration: float,
        output_dir: Path
    ) -> Dict[str, Path]:
        """
        Generate all frequency layers for a preset.
        
        Args:
            preset_name: Name of preset to use
            duration: Total duration in seconds
            output_dir: Directory to save layer files
            
        Returns:
            Dict mapping layer names to file paths
        """
        preset = self.PRESETS.get(preset_name)
        if not preset:
            raise ValueError(f"Unknown preset: {preset_name}")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        layers = {}
        
        # Generate binaural layer
        binaural = self.generate_binaural_layer(preset.binaural_phases)
        # Extend or trim to duration
        binaural = self._resize_to_duration(binaural, duration)
        binaural_path = output_dir / "binaural.wav"
        self._save_wav(binaural_path, binaural)
        layers["binaural"] = binaural_path
        
        # Generate Solfeggio layer
        solfeggio = self.generate_solfeggio_layer(
            preset.solfeggio_frequencies, duration
        )
        solfeggio_path = output_dir / "solfeggio.wav"
        self._save_wav(solfeggio_path, solfeggio)
        layers["solfeggio"] = solfeggio_path
        
        # Generate isochronic layer if requested
        if preset.include_isochronic:
            iso_duration = min(duration * 0.4, 600)  # Max 10 min
            isochronic = self.generate_isochronic_layer(6, iso_duration)
            isochronic = self._resize_to_duration(isochronic, duration, pad=True)
            iso_path = output_dir / "isochronic.wav"
            self._save_wav(iso_path, isochronic)
            layers["isochronic"] = iso_path
        
        # Generate breath layer if requested
        if preset.include_breath:
            breath = self.generate_breath_layer(duration)
            breath_path = output_dir / "breath.wav"
            self._save_wav(breath_path, breath)
            layers["breath"] = breath_path
        
        # Save preset config
        config_path = output_dir / "frequency_config.json"
        with open(config_path, 'w') as f:
            json.dump({
                "preset": preset_name,
                "duration": duration,
                "binaural_phases": [
                    {
                        "wave": p.wave_type,
                        "beat_hz": p.beat_hz,
                        "duration": p.duration_seconds,
                    }
                    for p in preset.binaural_phases
                ],
                "solfeggio": preset.solfeggio_frequencies,
                "isochronic": preset.include_isochronic,
                "breath": preset.include_breath,
            }, f, indent=2)
        layers["config"] = config_path
        
        return layers
    
    def _resize_to_duration(
        self,
        audio: np.ndarray,
        target_duration: float,
        pad: bool = False
    ) -> np.ndarray:
        """Resize audio to target duration by trimming or looping."""
        target_samples = int(self.sample_rate * target_duration)
        current_samples = len(audio)
        
        if current_samples >= target_samples:
            return audio[:target_samples]
        
        if pad:
            # Pad with zeros
            padded = np.zeros((target_samples, audio.shape[1]))
            padded[:current_samples] = audio
            return padded
        else:
            # Loop
            result = np.zeros((target_samples, audio.shape[1]))
            for i in range(0, target_samples, current_samples):
                end = min(i + current_samples, target_samples)
                result[i:end] = audio[:end - i]
            return result
    
    def _save_wav(self, path: Path, audio: np.ndarray):
        """Save audio as WAV file."""
        audio_int16 = (audio * 32767).astype(np.int16)
        wavfile.write(str(path), self.sample_rate, audio_int16)


def generate_frequencies(
    preset: str,
    duration: float,
    output_dir: str
) -> Dict[str, Path]:
    """Quick function to generate frequency layers."""
    generator = FrequencyGenerator()
    return generator.generate_all_layers(preset, duration, Path(output_dir))
