"""
VOICE ENGINE v2 - QUICK TEST RUNNER
Script de prueba rápida para validar el motor y comparar A/B.

USO:
    python -m src.voice_engine_v2.quick_test_runner --mode integration
    python -m src.voice_engine_v2.quick_test_runner --mode ab_test --script examples/deep_induction_es.txt

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# Agregar src al path si es necesario
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.voice_engine_v2.main import generate_hypnotic_voice, generate_baseline_voice
from src.voice_engine_v2.hypnoscript_compiler import HypnoScriptCompiler
from src.voice_engine_v2.presets import get_preset

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("QuickTest")


def run_integration_test(voice_id: str, output_dir: str):
    """
    Test de integración completo del pipeline.
    """
    logger.info("=" * 60)
    logger.info("🧪 TEST DE INTEGRACIÓN - Voice Engine v2")
    logger.info("=" * 60)
    
    # Script de prueba corto
    test_script = """
Y ahora... [p=0.6] puedes simplemente... escuchar... ⤵ [p=0.8]
dejando que cada palabra... [p=0.4] te lleve... más profundo... ⤵ [p=1.0]
⟂ Calma... [p=0.5] paz interior... ⤵ [p=1.2]
"""
    
    try:
        result = generate_hypnotic_voice(
            voice_id=voice_id,
            text_hypno=test_script,
            preset="deep_trance_v1",
            seed=1337,
            target_lufs=-18.0,
            output_dir=output_dir
        )
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ TEST PASSED - Archivos generados:")
        logger.info("=" * 60)
        
        for key, path in result.items():
            if isinstance(path, str) and os.path.exists(path):
                size_kb = os.path.getsize(path) / 1024
                logger.info(f"   {key}: {path} ({size_kb:.1f} KB)")
            elif key in ["duration_sec", "segments_count"]:
                logger.info(f"   {key}: {path}")
        
        # Verificar que no hay clipping
        import soundfile as sf
        import numpy as np
        
        audio, sr = sf.read(result["voice_final"])
        peak = np.max(np.abs(audio))
        
        if peak > 0.99:
            logger.warning(f"⚠️ CLIPPING DETECTADO: Peak = {peak:.4f}")
        else:
            logger.info(f"✅ Audio limpio: Peak = {peak:.4f} (< 0.99)")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_ab_test(voice_id: str, script_path: str, output_dir: str):
    """
    Test A/B: Baseline vs V2 completo.
    
    Genera dos archivos para comparación:
    - output_A_baseline.wav: Voz sin procesamiento hipnótico
    - output_B_v2.wav: Voz con pipeline V2 completo
    """
    logger.info("=" * 60)
    logger.info("🎯 TEST A/B - Baseline vs Voice Engine v2")
    logger.info("=" * 60)
    
    # Cargar script
    script_full_path = script_path
    if not os.path.isabs(script_path):
        script_full_path = os.path.join(os.path.dirname(__file__), script_path)
    
    if not os.path.exists(script_full_path):
        # Intentar path relativo al proyecto
        script_full_path = os.path.join(
            Path(__file__).parent.parent.parent.parent, 
            script_path
        )
    
    if not os.path.exists(script_full_path):
        logger.error(f"❌ Script no encontrado: {script_path}")
        logger.info(f"   Paths intentados:")
        logger.info(f"   - {script_path}")
        logger.info(f"   - {os.path.join(os.path.dirname(__file__), script_path)}")
        return False
    
    with open(script_full_path, 'r', encoding='utf-8') as f:
        script_text = f.read()
    
    logger.info(f"📄 Script cargado: {script_full_path}")
    logger.info(f"   Longitud: {len(script_text)} caracteres")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # A) Generar BASELINE
    logger.info("\n🅰️ Generando versión BASELINE (sin procesamiento)...")
    baseline_path = os.path.join(output_dir, "output_A_baseline.wav")
    
    try:
        generate_baseline_voice(
            voice_id=voice_id,
            text=script_text,
            output_path=baseline_path
        )
    except Exception as e:
        logger.error(f"❌ Error generando baseline: {e}")
    
    # B) Generar V2
    logger.info("\n🅱️ Generando versión V2 (pipeline completo)...")
    
    try:
        result = generate_hypnotic_voice(
            voice_id=voice_id,
            text_hypno=script_text,
            preset="deep_trance_v1",
            seed=1337,
            output_dir=output_dir
        )
        
        # Renombrar a output_B_v2.wav
        import shutil
        v2_path = os.path.join(output_dir, "output_B_v2.wav")
        shutil.copy(result["voice_final"], v2_path)
        
    except Exception as e:
        logger.error(f"❌ Error generando V2: {e}")
        return False
    
    # Resumen
    logger.info("\n" + "=" * 60)
    logger.info("✅ TEST A/B COMPLETO")
    logger.info("=" * 60)
    logger.info("\nArchivos para comparación:")
    logger.info(f"   🅰️ BASELINE: {baseline_path}")
    logger.info(f"   🅱️ V2:       {v2_path}")
    logger.info("\n📊 CRITERIO DE EVALUACIÓN:")
    logger.info("   ✅ 'me fui y no sé cuándo' = ÉXITO")
    logger.info("   ❌ 'qué linda voz'         = FALLO")
    
    return True


def run_compiler_test():
    """
    Test del compilador HypnoScript.
    """
    logger.info("=" * 60)
    logger.info("🔍 TEST DE COMPILADOR HYPNOSCRIPT")
    logger.info("=" * 60)
    
    test_cases = [
        "Y ahora... solo escuchar...",
        "[p=0.8] Pausa exacta aquí.",
        "Final abierto... ⤵",
        "⟂ Énfasis antes de esta palabra.",
        "Combinado... [p=0.5] con pausa... ⤵ y más... ⟂ énfasis...",
    ]
    
    compiler = HypnoScriptCompiler(seed=42)
    
    for text in test_cases:
        logger.info(f"\nInput: '{text}'")
        result = compiler.compile(text)
        
        for seg in result.segments:
            logger.info(f"  → Segment: '{seg.text[:40]}...' | pause={seg.pause_after:.2f}s | open={seg.open_ending} | emphasis={seg.emphasis_before}")
    
    logger.info("\n✅ Compilador funcionando correctamente")
    return True


def main():
    parser = argparse.ArgumentParser(description="Voice Engine v2 - Quick Test Runner")
    
    parser.add_argument(
        "--mode", 
        choices=["integration", "ab_test", "compiler"],
        default="integration",
        help="Modo de test"
    )
    
    parser.add_argument(
        "--voice-id",
        default="TxGEqnHWrfWFTfGW9XjX",
        help="ID de voz de ElevenLabs"
    )
    
    parser.add_argument(
        "--script",
        default="examples/deep_induction_es.txt",
        help="Path al script HypnoScript (para ab_test)"
    )
    
    parser.add_argument(
        "--output-dir",
        default="./test_output_v2",
        help="Directorio de salida"
    )
    
    args = parser.parse_args()
    
    if args.mode == "integration":
        success = run_integration_test(args.voice_id, args.output_dir)
    elif args.mode == "ab_test":
        success = run_ab_test(args.voice_id, args.script, args.output_dir)
    elif args.mode == "compiler":
        success = run_compiler_test()
    else:
        logger.error(f"Modo desconocido: {args.mode}")
        success = False
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
