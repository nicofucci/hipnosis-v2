"""
Project Manager for Hypnosis Audio Factory.
Handles creation, organization, and management of audio enhancement projects.
"""

import os
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict, field


@dataclass
class ProjectManifest:
    """Metadata for an audio enhancement project."""
    name: str
    created_at: str
    source_file: str
    source_duration: float = 0.0
    sample_rate: int = 48000
    status: str = "created"
    quality_score_original: float = 0.0
    quality_score_enhanced: float = 0.0
    layers: List[str] = field(default_factory=list)
    preset: str = "custom"
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProjectManifest':
        return cls(**data)


class ProjectManager:
    """
    Manages audio enhancement projects with organized folder structures.
    
    Each project contains:
    - original/: Source audio file
    - separated/: Voice, music, bass separated tracks
    - analysis/: Spectral analysis, quality reports
    - layers/: Generated frequency layers
    - enhanced/: Mixed and mastered outputs
    - presets/: Frequency configurations
    """
    
    PROJECTS_ROOT = Path("/home/leoslo/Hipnosis/storage/projects")
    
    FOLDER_STRUCTURE = [
        "original",
        "separated",
        "analysis",
        "layers",
        "enhanced/drafts",
        "enhanced/final",
        "presets",
    ]
    
    def __init__(self, projects_root: Optional[Path] = None):
        self.projects_root = projects_root or self.PROJECTS_ROOT
        self.projects_root.mkdir(parents=True, exist_ok=True)
    
    def create_project(
        self,
        name: str,
        source_file: str,
        copy_source: bool = True
    ) -> Path:
        """
        Create a new project from a source audio file.
        
        Args:
            name: Project name (will be slugified for folder)
            source_file: Path to the source audio file
            copy_source: Whether to copy the source file to the project
            
        Returns:
            Path to the created project directory
        """
        # Slugify project name
        slug = self._slugify(name)
        project_path = self.projects_root / slug
        
        if project_path.exists():
            raise ValueError(f"Project '{name}' already exists at {project_path}")
        
        # Create folder structure
        for folder in self.FOLDER_STRUCTURE:
            (project_path / folder).mkdir(parents=True, exist_ok=True)
        
        # Copy source file
        source_path = Path(source_file)
        if not source_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_file}")
        
        dest_source = project_path / "original" / source_path.name
        if copy_source:
            shutil.copy2(source_path, dest_source)
        else:
            # Create symlink
            dest_source.symlink_to(source_path.absolute())
        
        # Create manifest
        manifest = ProjectManifest(
            name=name,
            created_at=datetime.now().isoformat(),
            source_file=str(dest_source.relative_to(project_path)),
            status="created"
        )
        
        self._save_manifest(project_path, manifest)
        
        return project_path
    
    def get_project(self, name: str) -> Optional[Path]:
        """Get project path by name."""
        slug = self._slugify(name)
        project_path = self.projects_root / slug
        return project_path if project_path.exists() else None
    
    def load_manifest(self, project_path: Path) -> ProjectManifest:
        """Load project manifest."""
        manifest_path = project_path / "manifest.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest not found: {manifest_path}")
        
        with open(manifest_path, 'r') as f:
            data = json.load(f)
        
        return ProjectManifest.from_dict(data)
    
    def update_manifest(
        self,
        project_path: Path,
        **updates
    ) -> ProjectManifest:
        """Update project manifest with new values."""
        manifest = self.load_manifest(project_path)
        
        for key, value in updates.items():
            if hasattr(manifest, key):
                setattr(manifest, key, value)
        
        self._save_manifest(project_path, manifest)
        return manifest
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all projects with basic info."""
        projects = []
        
        for project_dir in self.projects_root.iterdir():
            if project_dir.is_dir():
                try:
                    manifest = self.load_manifest(project_dir)
                    projects.append({
                        "name": manifest.name,
                        "path": str(project_dir),
                        "status": manifest.status,
                        "created_at": manifest.created_at,
                        "quality_original": manifest.quality_score_original,
                        "quality_enhanced": manifest.quality_score_enhanced,
                    })
                except Exception:
                    # Skip invalid projects
                    pass
        
        return sorted(projects, key=lambda x: x["created_at"], reverse=True)
    
    def delete_project(self, name: str, confirm: bool = False) -> bool:
        """Delete a project and all its files."""
        if not confirm:
            raise ValueError("Must confirm deletion with confirm=True")
        
        project_path = self.get_project(name)
        if project_path and project_path.exists():
            shutil.rmtree(project_path)
            return True
        return False
    
    def get_project_paths(self, project_path: Path) -> Dict[str, Path]:
        """Get all standard paths within a project."""
        return {
            "root": project_path,
            "original": project_path / "original",
            "separated": project_path / "separated",
            "analysis": project_path / "analysis",
            "layers": project_path / "layers",
            "enhanced_drafts": project_path / "enhanced" / "drafts",
            "enhanced_final": project_path / "enhanced" / "final",
            "presets": project_path / "presets",
        }
    
    def _slugify(self, name: str) -> str:
        """Convert project name to URL-safe slug."""
        import re
        slug = name.lower()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '_', slug)
        return slug.strip('_')
    
    def _save_manifest(self, project_path: Path, manifest: ProjectManifest):
        """Save manifest to project directory."""
        manifest_path = project_path / "manifest.json"
        with open(manifest_path, 'w') as f:
            json.dump(manifest.to_dict(), f, indent=2, ensure_ascii=False)


# Convenience function
def create_project(name: str, source_file: str) -> Path:
    """Quick function to create a new project."""
    manager = ProjectManager()
    return manager.create_project(name, source_file)
