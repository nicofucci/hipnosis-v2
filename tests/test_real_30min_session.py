#!/usr/bin/env python3
"""
FASE 1 HOTFIX - Real 20-Minute Session Test
Genera una sesión completa de hipnosis de 20 minutos con Time-Stretch activo.
"""

import os
import sys
import soundfile as sf
import logging
from datetime import datetime

# Setup path
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)
logger = logging.getLogger("RealSessionTest")

def create_hypnosis_script():
    """
    Script de hipnosis realista con pausas estratégicas.
    Diseñado para expandirse a 20 minutos exactos.
    """
    return """
Bienvenido a esta sesión de hipnosis profunda, Nico.
Encuentra una posición cómoda donde puedas relajarte completamente.
Cierra tus ojos suavemente.
[pausa de 10 segundos]

Respira profundamente.
Inhala por la nariz, suavemente.
Retén el aire por un momento.
Ahora exhala lentamente por la boca.
[pausa de 15 segundos]

Con cada respiración, te sientes más y más relajado.
Tu cuerpo se vuelve más pesado.
Tus músculos se aflojann completamente.
[pausa de 15 segundos]

Siente cómo tus hombros se relajan.
Tu cuello libera toda tensión.
Tu mandíbula está completamente suelta.
[pausa de 20 segundos]

Ahora, imagina una escalera frente a ti.
Una hermosa escalera de diez escalones.
Con cada escalón que bajes, te hundirás más profundo en relajación.
[pausa de 10 segundos]

Diez... bajando el primer escalón... profundamente relajado.
Nueve... más y más profundo.
Ocho... liberando toda preocupación.
Siete... flotando en paz.
[pausa de 15 segundos]

Seis... más profundo aún.
Cinco... completamente en calma.
Cuatro... tu mente está clara y serena.
Tres... casi en el fondo.
[pausa de 15 segundos]

Dos... tan cerca de la relajación total.
Uno... has llegado.
Estás completamente relajado, Nico.
En estado de trance profundo.
[pausa de 20 segundos]

En este estado de paz absoluta, tu mente subconsciente está abierta.
Receptiva a sugestiones positivas.
Cada palabra penetra profundamente en tu ser.
[pausa de 15 segundos]

Eres una persona poderosa.
Capaz de lograr todo lo que te propongas.
Tu confianza crece día a día.
[pausa de 20 segundos]

Tu mente es clara y enfocada.
Cada desafío es una oportunidad.
Te sientes en paz con quien eres.
[pausa de 15 segundos]

Ahora, vamos a profundizar aún más.
Cuenta conmigo desde uno hasta cinco.
Con cada número, te hundirás el doble de profundo.
[pausa de 10 segundos]

Uno... hundiéndote.
Dos... profundizando.
Tres... más y más profundo.
Cuatro... casi en el nivel más profundo.
Cinco... completamente sumergido en trance.
[pausa de 25 segundos]

En este nivel profundo, tu mente es como un jardín.
Plantas semillas de positividad.
De éxito, de amor, de paz.
Estas semillas crecerán y florecerán.
[pausa de 20 segundos]

Visualiza tu mejor versión.
Esa persona que deseas ser.
Siente cómo te conviertes en ella ahora mismo.
[pausa de 25 segundos]

Absorbe esta energía positiva.
Llena cada célula de tu cuerpo con luz dorada.
Esta luz te protege y te fortalece.
[pausa de 20 segundos]

Ahora es momento de regresar lentamente.
Traeré de vuelta toda esta paz y poder.
Conservando todo lo que has ganado aquí.
[pausa de 15 segundos]

Voy a contar del uno al diez.
Con cada número, te sentirás más despierto.
Pero mantendrás esta sensación de calma y poder.
[pausa de 10 segundos]

Uno... comenzando a despertar.
Dos... tu energía regresa.
Tres... moviendo suavemente los dedos.
Cuatro... respirando más profundamente.
[pausa de 10 segundos]

Cinco... a mitad de camino.
Seis... sintiendo tu cuerpo.
Siete... preparándote para abrir los ojos.
Ocho... casi despierto.
[pausa de 10 segundos]

Nueve... listo para regresar completamente.
Diez... abre tus ojos, Nico.

Bienvenido de vuelta.
Te sientes renovado, empoderado y en paz.
[pausa de 5 segundos]
"""

def test_real_20min_session():
    """
    Genera sesión real de 30 minutos con Time-Stretch activo.
    """
    
    print("\n" + "=" * 80)
    print("🔧 TEST: REAL 30-MINUTE SESSION GENERATION (WITH TIME-STRETCH)")
    print("=" * 80)
    
    # Configuration
    target_duration = 1800.0  # 30 minutes - Elite Performance
    sample_rate = 48000
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/test_timestretch_20min_{timestamp}.wav"
    
    print(f"\n📋 Test Configuration:")
    print(f"   Target Duration: {target_duration}s ({target_duration/60:.1f} minutes)")
    print(f"   Sample Rate: {sample_rate}Hz")
    print(f"   Output: {output_path}")
    
    # Create script
    script = create_hypnosis_script()
    
    # Count explicit pauses
    import re
    pause_matches = re.findall(r'\[pausa de (\d+) segundos?\]', script)
    num_pauses = len(pause_matches)
    total_explicit_pause = sum(int(p) for p in pause_matches)
    
    print(f"\n📝 Script Analysis:")
    print(f"   Lines: {len(script.splitlines())}")
    print(f"   Explicit Pauses: {num_pauses}")
    print(f"   Total Explicit Pause Time: {total_explicit_pause}s")
    
    # Estimate voice duration (rough)
    sentences = [s.strip() for s in re.split(r'[.?!]', script) if s.strip() and '[pausa' not in s]
    estimated_voice = len(sentences) * 3.0  # ~3s per sentence
    estimated_total = estimated_voice + total_explicit_pause
    gap_expected = target_duration - estimated_total
    
    print(f"   Estimated Voice: ~{estimated_voice:.0f}s")
    print(f"   Estimated Total (before stretch): ~{estimated_total:.0f}s")
    print(f"   Expected Gap to Fill: ~{gap_expected:.0f}s")
    
    # Create renderer
    print(f"\n🔧 Initializing AudioRenderer...")
    renderer = AudioRenderer(sample_rate=sample_rate)
    
    # Create MixPlan with Trance Engine (963Hz Vision Profile)
    print(f"🌌 Creating MixPlan with Trance Engine (Vision Profile)...")
    
    sonic_track = TrackSpec(
        type="binaural",
        source_type="generator",
        source_ref="gen:trance:vision:963:4.5",  # Vision profile
        gain_db=-10.0,
        duck_group=1,
        start_ms=0,
        pan=0.0,
        loop=False
    )
    
    plan = MixPlan(tracks=[sonic_track])
    
    # Render with Time-Stretch
    print(f"\n🚀 Rendering Session with Time-Stretch ENABLED...")
    print(f"   (This will take a few minutes - generating voice via ElevenLabs)")
    print(f"   Watch for 🎯 TIME-STRETCH ANALYSIS in logs...\n")
    
    os.makedirs("storage", exist_ok=True)
    
    try:
        renderer.render_mix(
            mix_plan=plan,
            script_text=script,
            output_path=output_path,
            duration_sec=target_duration,  # ← Time-Stretch activo
            use_cloud_voice=True,
            mastering_options={
                "sidechain": True,
                "pitch_shift": False
            }
        )
        
        print(f"\n✅ Render Completed!")
        
        # Validate
        if os.path.exists(output_path):
            info = sf.info(output_path)
            actual_duration = info.duration
            error = abs(actual_duration - target_duration)
            error_pct = (error / target_duration) * 100
            
            print(f"\n" + "=" * 80)
            print(f"📊 VALIDATION RESULTS")
            print("=" * 80)
            print(f"   Output File: {output_path}")
            print(f"   File Size: {os.path.getsize(output_path) / 1_000_000:.2f} MB")
            print(f"   Sample Rate: {info.samplerate}Hz")
            print(f"   Channels: {info.channels}")
            print(f"   Bit Depth: {info.subtype}")
            print(f"\n   ⏱️  DURATION:")
            print(f"   Target: {target_duration:.2f}s ({target_duration/60:.2f} min)")
            print(f"   Actual: {actual_duration:.2f}s ({actual_duration/60:.2f} min)")
            print(f"   Error: {error:.2f}s ({error_pct:.3f}%)")
            
            # Verdict
            print(f"\n   🎯 VERDICT:")
            if error < 1.0:
                print(f"   ✅ OPTIMAL - Error < 1 second")
                print(f"   🎉 Time-Stretch funcionando PERFECTAMENTE!")
                verdict = "OPTIMAL"
            elif error < 5.0:
                print(f"   ✅ GOOD - Error < 5 seconds")
                print(f"   ⚠️  Aceptable, pero puede mejorar precisión.")
                verdict = "GOOD"
            else:
                print(f"   ❌ FAILED - Error > 5 seconds")
                print(f"   ⚠️  Sistema requiere ajustes.")
                verdict = "FAILED"
            
            # Phi Analysis
            phi_ratio = 0.618
            phi_point_target = target_duration * phi_ratio
            phi_point_actual = actual_duration * phi_ratio
            
            print(f"\n   📐 RATIO PHI ANALYSIS:")
            print(f"   Phi Point (0.618): {phi_point_actual:.2f}s ({phi_point_actual/60:.2f} min)")
            print(f"   Target Phi Point: {phi_point_target:.2f}s")
            print(f"   Phi Error: {abs(phi_point_actual - phi_point_target):.2f}s")
            
            # Run temporal analysis if available
            try:
                from src.analysis.temporal import analyze_temporal_structure
                print(f"\n   🔬 Running Temporal Analysis...")
                
                analysis = analyze_temporal_structure(output_path)
                print(f"   Analysis Verdict: {analysis.get('verdict', 'N/A')}")
                print(f"   Completeness: {analysis.get('completeness', 'N/A')}")
                
            except Exception as e:
                print(f"   ⚠️  Temporal analysis not available: {e}")
            
            print("\n" + "=" * 80)
            print(f"🎉 TEST COMPLETED - Verdict: {verdict}")
            print("=" * 80)
            
            return verdict == "OPTIMAL" or verdict == "GOOD"
        else:
            print(f"\n❌ ERROR: Output file not created!")
            return False
            
    except Exception as e:
        print(f"\n❌ RENDER FAILED!")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🔮 HIPNOSIS ENGINE - Time-Stretch Real Session Test")
    print("   Testing Phase 1 Hotfix with actual 20-minute generation\n")
    
    success = test_real_20min_session()
    
    if success:
        print("\n✅ All systems operational!")
        print("   Time-Stretch is working perfectly in production.\n")
        sys.exit(0)
    else:
        print("\n❌ Test failed - review logs above.\n")
        sys.exit(1)
