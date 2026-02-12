"""
Hypnosis Audio Factory CLI.
Command-line interface for managing audio enhancement projects.
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional
import subprocess

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.factory.project_manager import ProjectManager
from src.factory.deconstructors.source_separator import SourceSeparator
from src.factory.analyzers.spectral_analyzer import SpectralAnalyzer
from src.factory.analyzers.quality_scorer import QualityScorer
from src.factory.generators.frequency_generator import FrequencyGenerator
from src.factory.mixers.layer_mixer import LayerMixer, mix_project_layers


def cmd_new(args):
    """Create a new project from source audio."""
    print(f"🏭 Creating project: {args.name}")
    print(f"   Source: {args.source}")
    
    manager = ProjectManager()
    
    try:
        project_path = manager.create_project(args.name, args.source)
        print(f"   ✅ Project created at: {project_path}")
        
        # Auto-separate if requested
        if not args.no_separate:
            print("\n🎤 Separating audio sources...")
            separator = SourceSeparator()
            
            source_name = Path(args.source).name
            stems = separator.separate_for_project(
                project_path,
                source_name,
                device=args.device
            )
            
            for stem, path in stems.items():
                print(f"   ✅ {stem}: {path.name}")
            
            manager.update_manifest(project_path, status="separated")
        
        # Auto-analyze if requested
        if not args.no_analyze:
            cmd_analyze_impl(project_path, manager)
        
        print(f"\n✅ Project ready: {project_path}")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return 1
    
    return 0


def cmd_analyze(args):
    """Analyze a project."""
    manager = ProjectManager()
    project_path = manager.get_project(args.name)
    
    if not project_path:
        print(f"❌ Project not found: {args.name}")
        return 1
    
    return cmd_analyze_impl(project_path, manager)


def cmd_analyze_impl(project_path: Path, manager: ProjectManager):
    """Implementation of analyze command."""
    print(f"\n🔍 Analyzing project...")
    
    manifest = manager.load_manifest(project_path)
    source_path = project_path / manifest.source_file
    
    # Run spectral analysis
    analyzer = SpectralAnalyzer()
    analysis_path = project_path / "analysis" / "spectral_report.json"
    report = analyzer.analyze(str(source_path), str(analysis_path))
    
    print(f"   Duration: {report['duration_seconds']/60:.1f} min")
    print(f"   Sample rate: {report['sample_rate']} Hz")
    
    # Score quality
    scorer = QualityScorer()
    quality = scorer.score(report)
    
    quality_path = project_path / "analysis" / "quality_report.json"
    with open(quality_path, 'w') as f:
        json.dump(quality, f, indent=2)
    
    print(f"\n📊 Quality Score: {quality['total']}/100 ({quality['tier']})")
    for key, score in quality['scores'].items():
        bar = '█' * int(score / 5)
        print(f"   {key}: {score:.0f}% {bar}")
    
    if quality['recommendations']:
        print("\n💡 Recommendations:")
        for rec in quality['recommendations']:
            print(f"   • {rec}")
    
    # Update manifest
    manager.update_manifest(
        project_path,
        status="analyzed",
        quality_score_original=quality['total']
    )
    
    return 0


def cmd_enhance(args):
    """Generate frequency layers for a project."""
    manager = ProjectManager()
    project_path = manager.get_project(args.name)
    
    if not project_path:
        print(f"❌ Project not found: {args.name}")
        return 1
    
    print(f"🎚️ Enhancing project: {args.name}")
    print(f"   Preset: {args.preset}")
    
    # Get duration from source
    manifest = manager.load_manifest(project_path)
    
    # Try to get duration from analysis
    analysis_path = project_path / "analysis" / "spectral_report.json"
    if analysis_path.exists():
        with open(analysis_path) as f:
            analysis = json.load(f)
        duration = analysis.get("duration_seconds", 1500)
    else:
        duration = 1500  # Default 25 min
    
    # Generate frequency layers
    generator = FrequencyGenerator()
    layers_dir = project_path / "layers"
    
    layers = generator.generate_all_layers(
        args.preset,
        duration,
        layers_dir
    )
    
    print(f"\n✅ Generated layers:")
    for name, path in layers.items():
        if name != "config":
            print(f"   • {name}: {path.name}")
    
    manager.update_manifest(
        project_path,
        status="enhanced",
        preset=args.preset,
        layers=list(layers.keys())
    )
    
    return 0


def cmd_mix(args):
    """Mix all layers in a project."""
    manager = ProjectManager()
    project_path = manager.get_project(args.name)
    
    if not project_path:
        print(f"❌ Project not found: {args.name}")
        return 1
    
    print(f"🎛️ Mixing project: {args.name}")
    
    # Parse custom gains if provided
    gains = None
    if args.gains:
        gains = {}
        for pair in args.gains.split(','):
            name, value = pair.split('=')
            gains[name.strip()] = float(value.strip())
    
    output_name = args.output or "mixed.wav"
    
    output_path = mix_project_layers(project_path, gains, output_name)
    
    print(f"   ✅ Mixed: {output_path}")
    
    return 0


def cmd_export(args):
    """Export final audio in multiple formats."""
    manager = ProjectManager()
    project_path = manager.get_project(args.name)
    
    if not project_path:
        print(f"❌ Project not found: {args.name}")
        return 1
    
    print(f"📦 Exporting project: {args.name}")
    
    # Find source to export
    drafts_dir = project_path / "enhanced" / "drafts"
    source_wav = None
    
    if args.source:
        source_wav = drafts_dir / args.source
    else:
        # Find latest mix
        wavs = list(drafts_dir.glob("*.wav"))
        if wavs:
            source_wav = max(wavs, key=lambda p: p.stat().st_mtime)
    
    if not source_wav or not source_wav.exists():
        print(f"   ❌ No mixed audio found. Run 'mix' first.")
        return 1
    
    final_dir = project_path / "enhanced" / "final"
    final_dir.mkdir(parents=True, exist_ok=True)
    
    formats = args.formats.split(',')
    
    for fmt in formats:
        fmt = fmt.strip().lower()
        output = final_dir / f"enhanced.{fmt}"
        
        if fmt == "flac":
            cmd = [
                "ffmpeg", "-i", str(source_wav),
                "-c:a", "flac", "-compression_level", "8",
                str(output), "-y"
            ]
        elif fmt == "mp3":
            cmd = [
                "ffmpeg", "-i", str(source_wav),
                "-c:a", "libmp3lame", "-b:a", "320k",
                str(output), "-y"
            ]
        elif fmt == "wav":
            cmd = ["cp", str(source_wav), str(output)]
        else:
            print(f"   ⚠️ Unknown format: {fmt}")
            continue
        
        subprocess.run(cmd, capture_output=True)
        print(f"   ✅ {fmt.upper()}: {output}")
    
    # Re-analyze enhanced version
    if args.score:
        analyzer = SpectralAnalyzer()
        final_flac = final_dir / "enhanced.flac"
        if final_flac.exists():
            report = analyzer.analyze(str(final_flac))
            scorer = QualityScorer()
            quality = scorer.score(report)
            
            print(f"\n📊 Enhanced Quality: {quality['total']}/100 ({quality['tier']})")
            
            manager.update_manifest(
                project_path,
                status="exported",
                quality_score_enhanced=quality['total']
            )
    
    return 0


def cmd_list(args):
    """List all projects."""
    manager = ProjectManager()
    projects = manager.list_projects()
    
    if not projects:
        print("No projects found.")
        return 0
    
    print(f"📁 Projects ({len(projects)}):\n")
    
    for p in projects:
        quality_orig = p.get('quality_original', 0)
        quality_enh = p.get('quality_enhanced', 0)
        
        if quality_enh > 0:
            quality_str = f"{quality_orig:.0f} → {quality_enh:.0f}"
        elif quality_orig > 0:
            quality_str = f"{quality_orig:.0f}"
        else:
            quality_str = "N/A"
        
        print(f"  • {p['name']}")
        print(f"    Status: {p['status']} | Quality: {quality_str}")
        print(f"    Path: {p['path']}")
        print()
    
    return 0


def cmd_info(args):
    """Show detailed project info."""
    manager = ProjectManager()
    project_path = manager.get_project(args.name)
    
    if not project_path:
        print(f"❌ Project not found: {args.name}")
        return 1
    
    manifest = manager.load_manifest(project_path)
    paths = manager.get_project_paths(project_path)
    
    print(f"📁 Project: {manifest.name}")
    print(f"   Created: {manifest.created_at}")
    print(f"   Status: {manifest.status}")
    print(f"   Preset: {manifest.preset}")
    print(f"   Quality (orig): {manifest.quality_score_original}")
    print(f"   Quality (enh):  {manifest.quality_score_enhanced}")
    
    print("\n📂 Contents:")
    for name, path in paths.items():
        if path.is_dir():
            files = list(path.glob("*"))
            print(f"   {name}/: {len(files)} files")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Hypnosis Audio Factory - Enhance hypnotherapy audio"
    )
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # new command
    new_parser = subparsers.add_parser("new", help="Create new project")
    new_parser.add_argument("name", help="Project name")
    new_parser.add_argument("--source", "-s", required=True, help="Source audio file")
    new_parser.add_argument("--no-separate", action="store_true", help="Skip source separation")
    new_parser.add_argument("--no-analyze", action="store_true", help="Skip initial analysis")
    new_parser.add_argument("--device", default="cuda", help="Device for AI (cuda/cpu)")
    new_parser.set_defaults(func=cmd_new)
    
    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze project audio")
    analyze_parser.add_argument("name", help="Project name")
    analyze_parser.set_defaults(func=cmd_analyze)
    
    # enhance command
    enhance_parser = subparsers.add_parser("enhance", help="Generate frequency layers")
    enhance_parser.add_argument("name", help="Project name")
    enhance_parser.add_argument(
        "--preset", "-p",
        default="deep_trance",
        choices=list(FrequencyGenerator.PRESETS.keys()),
        help="Frequency preset"
    )
    enhance_parser.set_defaults(func=cmd_enhance)
    
    # mix command
    mix_parser = subparsers.add_parser("mix", help="Mix all layers")
    mix_parser.add_argument("name", help="Project name")
    mix_parser.add_argument("--gains", "-g", help="Custom gains (e.g., vocals=0.8,binaural=0.5)")
    mix_parser.add_argument("--output", "-o", help="Output filename")
    mix_parser.set_defaults(func=cmd_mix)
    
    # export command
    export_parser = subparsers.add_parser("export", help="Export final audio")
    export_parser.add_argument("name", help="Project name")
    export_parser.add_argument("--formats", "-f", default="flac,mp3", help="Output formats")
    export_parser.add_argument("--source", "-s", help="Source mix file")
    export_parser.add_argument("--score", action="store_true", help="Score enhanced audio")
    export_parser.set_defaults(func=cmd_export)
    
    # list command
    list_parser = subparsers.add_parser("list", help="List all projects")
    list_parser.set_defaults(func=cmd_list)
    
    # info command
    info_parser = subparsers.add_parser("info", help="Show project details")
    info_parser.add_argument("name", help="Project name")
    info_parser.set_defaults(func=cmd_info)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
