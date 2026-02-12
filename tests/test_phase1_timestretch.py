#!/usr/bin/env python3
"""
FASE 1 HOTFIX - Verification Script
Prueba el sistema Time-Stretch para asegurar duración exacta de 20 minutos.
"""

import os
import sys
import soundfile as sf
import logging

# Setup path
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("TimeStretchTest")

def test_time_stretch():
    """
    Test básico del sistema Time-Stretch.
    Script corto con pausas que debe expandirse a 20 minutos.
    """
    
    print("=" * 60)
    print("FASE 1 HOTFIX - TIME-STRETCH VERIFICATION")
    print("=" * 60)
    
    # Script de prueba con pausas explícitas
    test_script = """
    Cierra los ojos y respira profundamente. 
    [pausa de 15 segundos]
    
    Relaja tu mente completamente.
    [pausa de 15 segundos]
    
    Siente la paz interior.
    [pausa de 15 segundos]
    
    Conecta con tu ser interno, Nico.
    [pausa de 10 segundos]
    """
    
    # Target: 20 minutos = 1200 segundos
    target_duration = 1200.0
    
    # Create renderer
    renderer = AudioRenderer(sample_rate=48000)
    
    # Create output path
    os.makedirs("test_output", exist_ok=True)
    output_path = "test_output/time_stretch_test_20min.wav"
    
    # Create minimal MixPlan (solo frecuencia de fondo)
    sonic_track = TrackSpec(
        type="binaural",
        source_type="generator",
        source_ref="gen:binaural:963:4.5",  # 963Hz + 4.5Hz theta
        gain_db=-12.0,
        duck_group=1,
        start_ms=0,
        pan=0.0,
        loop=False
    )
    
    plan = MixPlan(tracks=[sonic_track])
    
    print(f"\n📝 Test Script:")
    print(f"   Lines: {len(test_script.splitlines())}")
    print(f"   Explicit Pauses: 4")
    print(f"   Target Duration: {target_duration}s ({target_duration/60:.1f} min)")
    
    print(f"\n🚀 Rendering with Time-Stretch enabled...\n")
    
    try:
        renderer.render_mix(
            mix_plan=plan,
            script_text=test_script,
            output_path=output_path,
            duration_sec=target_duration,  # This triggers time-stretch
            use_cloud_voice=True,
            mastering_options={"sidechain": True, "pitch_shift": False}
        )
        
        # Validate output
        print(f"\n✅ Render completed!")
        
        if os.path.exists(output_path):
            info = sf.info(output_path)
            actual_duration = info.duration
            duration_error = abs(actual_duration - target_duration)
            
            print(f"\n📊 VALIDATION RESULTS:")
            print(f"   Output File: {output_path}")
            print(f"   Target Duration: {target_duration:.2f}s")
            print(f"   Actual Duration: {actual_duration:.2f}s")
            print(f"   Error: {duration_error:.2f}s ({duration_error/target_duration*100:.2f}%)")
            print(f"   Sample Rate: {info.samplerate}Hz")
            print(f"   Channels: {info.channels}")
            
            # Verdict
            if duration_error < 1.0:  # Less than 1 second error
                print(f"\n🎯 VERDICT: ✅ OPTIMAL (Error < 1s)")
                print(f"   Precisión Quirúrgica alcanzada!")
                return True
            elif duration_error < 5.0:
                print(f"\n⚠️ VERDICT: ACCEPTABLE (Error < 5s)")
                print(f"   Funciona, pero puede mejorar precisión.")
                return True
            else:
                print(f"\n❌ VERDICT: FAILED (Error > 5s)")
                print(f"   Sistema de time-stretch no está funcionando correctamente.")
                return False
        else:
            print(f"\n❌ ERROR: Output file not created!")
            return False
            
    except Exception as e:
        print(f"\n❌ RENDER FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_time_stretch()
    sys.exit(0 if success else 1)
