"""
VOICE ENGINE v2 - MAIN ORCHESTRATOR
Motor de voz hipnótica "inevitable" usando ElevenLabs + post-procesado DSP.

Principio rector:
  ElevenLabs no hipnotiza. ElevenLabs solo pronuncia.
  El trance lo crea este motor con: timing, endings abiertos, 
  doble capa, respiración subliminal y mastering oscuro.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import os
import json
import logging
import numpy as np
import soundfile as sf
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

from .presets import get_preset, VoicePreset
from .hypnoscript_compiler import HypnoScriptCompiler, CompiledScript
from .elevenlabs_renderer import ElevenLabsRenderer
from .prosody_shaper import ProsodyShaper
from .dual_layer import DualLayerVoice
from .breath_injection import BreathInjection
from .mastering import HypnoMasterChain

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("VoiceEngineV2")

SAMPLE_RATE = 48000


@dataclass
class VoiceEngineOutput:
    """Resultado de la generación de voz hipnótica."""
    voice_main: str      # Path a voice_main.wav
    voice_sub: str       # Path a voice_sub.wav
    breath_layer: str    # Path a breath_layer.wav
    voice_final: str     # Path a voice_final.wav (mix masterizado)
    debug_timeline: str  # Path a debug_timeline.json
    duration_sec: float
    segments_count: int


def generate_hypnotic_voice(
    voice_id: str,
    text_hypno: str,
    lang: str = "es",
    preset: str = "deep_trance_v1",
    seed: int = 1337,
    target_lufs: float = -18.0,
    output_dir: str = "./output"
) -> Dict[str, Any]:
    """
    Genera una voz hipnótica "inevitable" a partir de un script HypnoScript.
    
    Args:
        voice_id: ID de voz de ElevenLabs.
        text_hypno: Guion con marcas HypnoScript.
        lang: Idioma (es, en).
        preset: Preset de configuración (deep_trance_v1, focus_alpha_v1).
        seed: Semilla para pausas reproducibles.
        target_lufs: Nivel objetivo en LUFS.
        output_dir: Directorio de salida para los archivos.
        
    Returns:
        Dict con paths a los archivos generados y metadata.
        
    Example:
        >>> result = generate_hypnotic_voice(
        ...     voice_id="TxGEqnHWrfWFTfGW9XjX",
        ...     text_hypno="Y ahora... [p=0.6] solo permitir... ⤵",
        ...     preset="deep_trance_v1"
        ... )
        >>> print(result["voice_final"])
        ./output/voice_final.wav
    """
    logger.info(f"🔮 Voice Engine v2 - Iniciando generación hipnótica")
    logger.info(f"   Preset: {preset} | Seed: {seed} | Target LUFS: {target_lufs}")
    
    # Crear directorio de salida
    os.makedirs(output_dir, exist_ok=True)
    
    # Obtener preset
    preset_config = get_preset(preset)
    
    # === PIPELINE ===
    
    # 1. COMPILAR HYPNOSCRIPT
    logger.info("📝 Fase 1: Compilando HypnoScript...")
    compiler = HypnoScriptCompiler(seed=seed)
    compiled = compiler.compile(text_hypno, pause_range=preset_config.pause_range)
    
    logger.info(f"   → {len(compiled.segments)} segmentos, ~{compiled.total_estimated_duration:.1f}s estimados")
    
    # 2. RENDERIZAR CHUNKS CON ELEVENLABS
    logger.info("🎙️ Fase 2: Renderizando chunks con ElevenLabs...")
    renderer = ElevenLabsRenderer(sample_rate=SAMPLE_RATE)
    voice_main, timeline = renderer.render_chunks(compiled, voice_id)
    
    # 3. APLICAR PROSODY SHAPER
    logger.info("⏱️ Fase 3: Aplicando Prosody Shaper...")
    shaper = ProsodyShaper(sample_rate=SAMPLE_RATE)
    voice_main = shaper.process_segments(voice_main, timeline)
    
    # 4. GENERAR DUAL LAYER (SUBCONSCIENTE)
    logger.info("🔮 Fase 4: Generando capa subconsciente (Layer 2)...")
    dual_layer = DualLayerVoice(sample_rate=SAMPLE_RATE)
    voice_sub = dual_layer.generate_layer2(
        voice_main,
        gain_db=preset_config.layer2_gain_db,
        pitch_semitones=preset_config.layer2_pitch_semitones,
        stretch_pct=preset_config.layer2_stretch_pct
    )
    
    # 5. GENERAR BREATH LAYER
    logger.info("🌬️ Fase 5: Inyectando capa de respiración...")
    breath_gen = BreathInjection(sample_rate=SAMPLE_RATE)
    breath_layer = breath_gen.generate_breath_layer(
        voice_main,
        timeline,
        gain_db=preset_config.breath_gain_db,
        bandpass=preset_config.breath_bandpass
    )
    
    # 6. MEZCLAR Y MASTERIZAR
    logger.info("🎛️ Fase 6: Aplicando Hypno Master Chain...")
    master = HypnoMasterChain(sample_rate=SAMPLE_RATE)
    
    # Alinear capas
    voice_main, voice_sub = dual_layer.align_layers(voice_main, voice_sub)
    
    # Mezclar
    mixed = master.mix_layers(voice_main, voice_sub, breath_layer)
    
    # Masterizar
    voice_final = master.process(
        mixed,
        lpf_final_hz=preset_config.lpf_final_hz,
        hpf_start_hz=preset_config.hpf_start_hz,
        target_lufs=target_lufs,
        compression_attack_ms=preset_config.compression_attack_ms,
        compression_release_ms=preset_config.compression_release_ms,
        gate_threshold_db=preset_config.gate_threshold_db,
        gate_release_ms=preset_config.gate_release_ms
    )
    
    # === GUARDAR OUTPUTS ===
    logger.info("💾 Guardando archivos de salida...")
    
    paths = {
        "voice_main": os.path.join(output_dir, "voice_main.wav"),
        "voice_sub": os.path.join(output_dir, "voice_sub.wav"),
        "breath_layer": os.path.join(output_dir, "breath_layer.wav"),
        "voice_final": os.path.join(output_dir, "voice_final.wav"),
        "debug_timeline": os.path.join(output_dir, "debug_timeline.json")
    }
    
    # Guardar WAVs (24-bit para calidad)
    sf.write(paths["voice_main"], voice_main, SAMPLE_RATE, subtype='PCM_24')
    sf.write(paths["voice_sub"], voice_sub, SAMPLE_RATE, subtype='PCM_24')
    sf.write(paths["breath_layer"], breath_layer, SAMPLE_RATE, subtype='PCM_24')
    sf.write(paths["voice_final"], voice_final, SAMPLE_RATE, subtype='PCM_24')
    
    # Guardar timeline debug
    debug_data = {
        "preset": preset,
        "seed": seed,
        "target_lufs": target_lufs,
        "sample_rate": SAMPLE_RATE,
        "total_duration_sec": len(voice_final) / SAMPLE_RATE,
        "segments_count": len(compiled.segments),
        "pacing_map": compiled.pacing_map,
        "timeline": timeline
    }
    
    with open(paths["debug_timeline"], 'w', encoding='utf-8') as f:
        json.dump(debug_data, f, indent=2, ensure_ascii=False)
    
    # === RESULTADO ===
    duration = len(voice_final) / SAMPLE_RATE
    
    logger.info(f"✅ Voice Engine v2 - Generación completa!")
    logger.info(f"   Duración: {duration:.2f}s ({duration/60:.1f} min)")
    logger.info(f"   Output: {paths['voice_final']}")
    
    return {
        **paths,
        "duration_sec": duration,
        "segments_count": len(compiled.segments),
        "preset_used": preset,
        "pacing_map": compiled.pacing_map
    }


def generate_baseline_voice(
    voice_id: str,
    text: str,
    output_path: str
) -> str:
    """
    Genera una voz baseline (sin procesamiento hipnótico) para comparación A/B.
    
    Args:
        voice_id: ID de voz de ElevenLabs.
        text: Texto plano sin marcas.
        output_path: Path de salida.
        
    Returns:
        Path al archivo generado.
    """
    logger.info("🎙️ Generando voz baseline (sin procesamiento)...")
    
    renderer = ElevenLabsRenderer(sample_rate=SAMPLE_RATE)
    
    # Limpiar marcas si las hay
    import re
    clean_text = re.sub(r'\[p=\d+\.?\d*\]|⤵|⟂|\.{3}', '', text)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    # Renderizar directo sin chunks
    audio = renderer._call_api(clean_text, voice_id)
    
    # Solo normalización básica
    master = HypnoMasterChain(sample_rate=SAMPLE_RATE)
    audio = master._normalize(audio, -18.0)
    
    # Guardar
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    sf.write(output_path, audio, SAMPLE_RATE, subtype='PCM_24')
    
    logger.info(f"✅ Baseline guardado: {output_path}")
    
    return output_path
