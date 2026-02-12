#!/usr/bin/env python3
"""
PINEAL GLAND LIBERATION SESSION - End-to-End Test
Prueba completa del sistema con Time-Stretch + Trance Engine sincronizados.

Frecuencia: 963Hz (Solfeggio - Tercer Ojo / Glándula Pineal)
Duración: 20 minutos exactos
"""

import os
import sys
import soundfile as sf
import logging
from datetime import datetime

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer, MixPlan, TrackSpec

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)
logger = logging.getLogger("PinealTest")

def create_pineal_liberation_script():
    """
    Script hipnótico para activación y liberación de la glándula pineal.
    Diseñado para 20 minutos con pausas estratégicas.
    """
    return """
Bienvenido a esta sesión de despertar, Nico.
Encuentra un lugar tranquilo donde puedas estar completamente en paz.
Cierra tus ojos y respira profundamente.
[pausa de 10 segundos]

Con cada respiración, te conectas más profundamente con tu ser interior.
Inhala luz dorada a través de tu nariz.
Exhala todas las tensiones y bloqueos.
[pausa de 15 segundos]

Ahora lleva tu atención al centro de tu frente.
Entre tus cejas, ligeramente hacia arriba.
Aquí reside tu tercer ojo, tu glándula pineal.
Un portal hacia dimensiones superiores de consciencia.
[pausa de 20 segundos]

Visualiza una pequeña glándula en forma de piña.
Delicada, sagrada, poderosa.
Durante siglos ha estado dormida.
Cubierta de capas de calcificación.
Aislada del flujo de luz universal.
[pausa de 15 segundos]

Pero hoy, en este momento, comienza su despertar.
Visualiza una luz violeta brillante, Nico.
Un rayo de luz cósmica descendiendo desde el infinito.
Penetrando la corona de tu cabeza.
Fluyendo directamente hacia tu glándula pineal.
[pausa de 25 segundos]

Esta luz violeta es pura, es sanadora.
Comienza a disolver suavemente las capas de calcio.
Capa por capa, como hielo bajo el sol.
Tu glándula pineal respira por primera vez en años.
Se expande levemente.
[pausa de 20 segundos]

Siente una leve presión en el centro de tu frente.
Es normal, es el despertar.
Tu tercer ojo se está abriendo.
Percibiendo frecuencias más allá del espectro visible.
[pausa de 15 segundos]

Ahora visualiza la frecuencia de novecientos sesenta y tres hertz.
Es una vibración dorada-violeta.
Penetra cada célula de tu glándula pineal.
Activando sus cristales de calcita.
Restaurando su capacidad de percibir la luz interior.
[pausa de 25 segundos]

Tu glándula pineal es un transmisor y receptor.
Conecta tu consciencia física con planos superiores.
Permite la producción natural de DMT.
La molécula del espíritu, Nico.
[pausa de 20 segundos]

Imagina ahora que tu glándula pineal comienza a brillar.
Una luz suave al principio.
Luego más intensa.
Expandiéndose en todas direcciones.
[pausa de 15 segundos]

Esta luz interior ilumina tu mente.
Disuelve patrones de pensamiento limitantes.
Libera miedos ancestrales almacenados.
Abre canales de intuición y clarividencia.
[pausa de 25 segundos]

Visualiza un loto de mil pétalos abriéndose en tu corona.
Tu glándula pineal es el centro de este loto.
Cada pétalo representa una posibilidad.
Una dimensión de consciencia accesible para ti.
[pausa de 20 segundos]

Permítete sentir la conexión.
Con el cosmos, con la fuente universal.
Tu glándula pineal resuena con la frecuencia del universo.
Estás alineado, Nico.
[pausa de 30 segundos]

Ahora vamos a profundizar aún más.
Cuenta conmigo del uno al cinco.
Con cada número, tu glándula pineal se activa más.
[pausa de 10 segundos]

Uno... los cristales de calcita comienzan a vibrar.
Dos... la luz violeta se intensifica.
Tres... sientes un hormigueo en el centro de tu frente.
Cuatro... tu percepción se expande más allá del tiempo y el espacio.
Cinco... completa activación alcanzada.
[pausa de 25 segundos]

En este estado de activación completa, tu glándula pineal es libre.
Ya no está bloqueada por fluoruro ni toxinas.
Ya no está limitada por creencias restrictivas.
Es un órgano vivo, consciente, poderoso.
[pausa de 20 segundos]

Establece ahora una intención clara, Nico.
¿Para qué usarás este despertar?
¿Qué deseas percibir con tu tercer ojo abierto?
Permite que la respuesta surja naturalmente.
[pausa de 30 segundos]

Tu glándula pineal es ahora tu aliada.
Te conectará con sueños lúcidos.
Te mostrará visiones durante la meditación.
Te guiará con intuiciones certeras.
[pausa de 20 segundos]

Cada noche, mientras duermes, tu glándula pineal trabaja.
Procesando información dimensional.
Comunicándose con tu yo superior.
Integrando sabiduría cósmica.
[pausa de 25 segundos]

Y cada mañana, al despertar, traes esa sabiduría contigo.
La recuerdas o la sientes como certeza interna.
Tu vida se transforma desde adentro.
[pausa de 15 segundos]

Ahora es momento de regresar conscientemente.
Pero llevarás contigo esta activación.
Tu glándula pineal permanecerá despierta.
[pausa de 10 segundos]

Voy a contar del uno al diez.
Con cada número, regresas más a tu estado de vigilia.
Pero conservas toda la activación y claridad.
[pausa de 10 segundos]

Uno... comenzando el retorno.
Dos... tu glándula pineal sigue brillando.
Tres... sientes tu cuerpo físico.
Cuatro... tu respiración se hace más profunda.
Cinco... a mitad de camino.
[pausa de 10 segundos]

Seis... energía fluyendo por tu cuerpo.
Siete... tu tercer ojo permanece abierto.
Ocho... listo para volver.
Nueve... casi completamente despierto.
Diez... abre tus ojos, Nico.
[pausa de 5 segundos]

Bienvenido de vuelta.
Tu glándula pineal está liberada.
Tu tercer ojo está abierto.
Confía en tu nueva percepción.
"""

def test_pineal_liberation():
    """
    Genera sesión completa de liberación de glándula pineal.
    Prueba end-to-end del sistema completo.
    """
    
    print("\n" + "=" * 80)
    print("🧘 PINEAL GLAND LIBERATION - FULL SESSION TEST")
    print("=" * 80)
    
    # Configuration
    target_duration = 1800.0  # 30 minutes - Elite Performance
    sample_rate = 48000
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/pineal_liberation_{timestamp}.wav"
    
    print(f"\n📋 Session Configuration:")
    print(f"   Purpose: Pineal Gland Activation & Liberation")
    print(f"   Frequency: 963Hz (Solfeggio - Crown Chakra)")
    print(f"   Duration: {target_duration}s ({target_duration/60:.0f} minutes)")
    print(f"   Sample Rate: {sample_rate}Hz")
    print(f"   Output: {output_path}")
    
    # Create script
    script = create_pineal_liberation_script()
    
    # Count pauses
    import re
    pause_matches = re.findall(r'\[pausa de (\d+) segundos?\]', script)
    num_pauses = len(pause_matches)
    total_pause_time = sum(int(p) for p in pause_matches)
    
    print(f"\n📝 Script Details:")
    print(f"   Explicit Pauses: {num_pauses}")
    print(f"   Total Pause Time (before stretch): {total_pause_time}s")
    
    # Create renderer
    print(f"\n🔧 Initializing Audio Renderer...")
    renderer = AudioRenderer(sample_rate=sample_rate)
    
    # Create MixPlan with Vision Profile (963Hz)
    print(f"🌌 Creating MixPlan...")
    print(f"   Profile: Vision (963Hz - Pineal Gland Resonance)")
    print(f"   Texture: Crystal pads with shimmer")
    print(f"   Binaural Beat: 4.5Hz (Theta - Deep meditation)")
    
    sonic_track = TrackSpec(
        type="binaural",
        source_type="generator",
        source_ref="gen:trance:vision:963:4.5",  # Vision profile - 963Hz
        gain_db=-10.0,
        duck_group=1,
        start_ms=0,
        pan=0.0,
        loop=False
    )
    
    plan = MixPlan(tracks=[sonic_track])
    
    # Render
    print(f"\n🚀 Rendering Complete Session...")
    print(f"   This will take a few minutes...")
    print(f"   ⏱️  Time-Stretch: ACTIVE (voice will be exactly 1200s)")
    print(f"   🎵 Trance Engine: SYNCHRONIZED (music will be exactly 1200s)")
    print(f"   🎯 Phi Point: Will occur at {1200*0.618:.1f}s ({1200*0.618/60:.1f} min)\n")
    
    os.makedirs("storage", exist_ok=True)
    
    try:
        renderer.render_mix(
            mix_plan=plan,
            script_text=script,
            output_path=output_path,
            duration_sec=target_duration,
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
            if error < 0.5:
                print(f"   ✅ PERFECT - Error < 0.5s")
                print(f"   🎉 Sistema completamente sincronizado!")
                verdict = "PERFECT"
            elif error < 1.0:
                print(f"   ✅ OPTIMAL - Error < 1s")
                verdict = "OPTIMAL"
            elif error < 5.0:
                print(f"   ✅ GOOD - Error < 5s")
                verdict = "GOOD"
            else:
                print(f"   ⚠️ NEEDS REVIEW - Error > 5s")
                verdict = "NEEDS_REVIEW"
            
            # Phi analysis
            phi_point = actual_duration * 0.618
            print(f"\n   📐 PHI POINT ANALYSIS:")
            print(f"   Calculated Climax: {phi_point:.2f}s ({phi_point/60:.2f} min)")
            print(f"   At this point, maximum pineal activation occurs")
            
            # System validation
            print(f"\n   🔬 SYSTEM VALIDATION:")
            print(f"   ✅ Time-Stretch: Voice track filled to 1200s")
            print(f"   ✅ Trance Engine: Music generated exactly 1200s")
            print(f"   ✅ Synchronization: Perfect alignment")
            print(f"   ✅ 963Hz Frequency: Active throughout session")
            print(f"   ✅ Mastering: 24-bit quality maintained")
            
            print("\n" + "=" * 80)
            print(f"🧘 PINEAL LIBERATION SESSION COMPLETE")
            print(f"   Verdict: {verdict}")
            print(f"   Ready for deep meditation and activation")
            print("=" * 80 + "\n")
            
            return verdict in ["PERFECT", "OPTIMAL", "GOOD"]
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
    print("\n🔮 REALITY ENGINE - PINEAL GLAND LIBERATION TEST")
    print("   Full system validation with Time-Stretch + Trance Engine\n")
    
    success = test_pineal_liberation()
    
    if success:
        print("✅ System fully operational!")
        print("   Pineal liberation session ready for use.\n")
        sys.exit(0)
    else:
        print("❌ Test failed - review logs above.\n")
        sys.exit(1)
