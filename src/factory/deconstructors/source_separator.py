"""
Source Separator using Demucs (Meta AI).
Separates audio into: vocals, drums, bass, other (accompaniment).
"""

import os
import subprocess
import shutil
from pathlib import Path
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)


class SourceSeparator:
    """
    Audio source separation using Demucs.
    
    Separates hypnotherapy audio into:
    - vocals: Voice/speech content
    - accompaniment: Music, tones, background
    - bass: Low frequency content (optional)
    - drums: Rhythmic elements (optional)
    """
    
    # Available Demucs models
    MODELS = {
        "htdemucs": "Standard 4-stem model",
        "htdemucs_ft": "Fine-tuned for better vocals (recommended)",
        "htdemucs_6s": "6-stem model (includes piano, guitar)",
        "mdx_extra": "MDX competition winner",
    }
    
    DEFAULT_MODEL = "htdemucs_ft"
    
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self._check_demucs_installed()
    
    def _check_demucs_installed(self) -> bool:
        """Check if Demucs is available."""
        try:
            result = subprocess.run(
                ["demucs", "--help"],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except FileNotFoundError:
            logger.warning("Demucs not found. Install with: pip install demucs")
            return False
    
    def separate(
        self,
        audio_path: str,
        output_dir: str,
        two_stems: bool = True,
        stems: Optional[List[str]] = None,
        mp3: bool = False,
        mp3_bitrate: int = 320,
        float32: bool = True,
        device: str = "cuda",
    ) -> Dict[str, Path]:
        """
        Separate audio into component stems.
        
        Args:
            audio_path: Path to input audio file
            output_dir: Directory to save separated stems
            two_stems: If True, only separate vocals/accompaniment (faster)
            stems: Specific stems to extract (e.g., ["vocals", "bass"])
            mp3: Export as MP3 instead of WAV
            mp3_bitrate: Bitrate for MP3 export
            float32: Use 32-bit float for better quality
            device: "cuda" for GPU, "cpu" for CPU
            
        Returns:
            Dict mapping stem names to file paths
        """
        audio_path = Path(audio_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Build command
        cmd = [
            "demucs",
            "-n", self.model,
            "-o", str(output_dir),
            "--device", device,
        ]
        
        if two_stems:
            cmd.extend(["--two-stems", "vocals"])
        
        if stems:
            for stem in stems:
                cmd.extend(["--stem", stem])
        
        if mp3:
            cmd.extend(["--mp3", "--mp3-bitrate", str(mp3_bitrate)])
        
        if float32:
            cmd.append("--float32")
        
        cmd.append(str(audio_path))
        
        logger.info(f"Running Demucs: {' '.join(cmd)}")
        
        # Run separation
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            logger.info("Separation completed successfully")
        except subprocess.CalledProcessError as e:
            logger.error(f"Demucs failed: {e.stderr}")
            raise RuntimeError(f"Source separation failed: {e.stderr}")
        
        # Find output files
        # Demucs creates: output_dir/model_name/track_name/stem.wav
        stem_dir = output_dir / self.model / audio_path.stem
        
        stems_found = {}
        ext = "mp3" if mp3 else "wav"
        
        for stem_file in stem_dir.glob(f"*.{ext}"):
            stem_name = stem_file.stem
            stems_found[stem_name] = stem_file
        
        # Move files to output_dir root for cleaner structure
        final_stems = {}
        for stem_name, stem_path in stems_found.items():
            dest = output_dir / f"{stem_name}.{ext}"
            shutil.move(str(stem_path), str(dest))
            final_stems[stem_name] = dest
        
        # Clean up Demucs folder structure
        model_dir = output_dir / self.model
        if model_dir.exists():
            shutil.rmtree(model_dir)
        
        return final_stems
    
    def separate_for_project(
        self,
        project_path: Path,
        source_filename: str,
        device: str = "cuda"
    ) -> Dict[str, Path]:
        """
        Separate audio for an existing project.
        
        Args:
            project_path: Path to project directory
            source_filename: Name of source file in original/ folder
            device: Processing device
            
        Returns:
            Dict of separated stem paths
        """
        source_path = project_path / "original" / source_filename
        output_dir = project_path / "separated"
        
        return self.separate(
            str(source_path),
            str(output_dir),
            two_stems=True,
            device=device
        )


def separate_audio(
    audio_path: str,
    output_dir: str,
    vocals_only: bool = True
) -> Dict[str, Path]:
    """
    Quick function to separate audio.
    
    Args:
        audio_path: Input audio file
        output_dir: Output directory for stems
        vocals_only: If True, only separate vocals/no_vocals
        
    Returns:
        Dict of stem paths
    """
    separator = SourceSeparator()
    return separator.separate(
        audio_path,
        output_dir,
        two_stems=vocals_only
    )
