#!/usr/bin/env python3
"""
PINEAL LIBERATION - SIMPLIFIED TEST (Voice Only)
Usa solo Time-Stretch con ambient processing simple.
Evita Trance Engine complejo para validación rápida.
"""

import os
import sys
import numpy as np
import soundfile as sf
import scipy.signal as signal
from datetime import datetime

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer

def create_pineal_script():
    """Script de liberación pineal"""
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
Tu glándula pineal resuena con frecuencia del universo.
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

def add_simple_ambience(voice_audio, sample_rate):
    """
    Agrega procesamiento ambiental simple al voice track.
    Sin Trance Engine complejo, solo efectos sutiles.
    """
    print("   🎵 Adding simple ambient processing...")
    
    # Convert to stereo if mono
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio.copy()
    
    # 1. Simple reverb using convolution
    print("      - Adding subtle reverb...")
    reverb_ir_length = int(sample_rate * 2.0)  # 2 second reverb
    reverb_ir = np.random.randn(reverb_ir_length) * np.exp(-4 * np.linspace(0, 1, reverb_ir_length))
    reverb_ir = reverb_ir / np.max(np.abs(reverb_ir))
    
    left_reverb = signal.fftconvolve(voice_stereo[:, 0], reverb_ir, mode='same')
    right_reverb = signal.fftconvolve(voice_stereo[:, 1], reverb_ir, mode='same')
    
    # Mix dry/wet
    reverb_mix = 0.15
    voice_stereo[:, 0] = voice_stereo[:, 0] * (1 - reverb_mix) + left_reverb * reverb_mix
    voice_stereo[:, 1] = voice_stereo[:, 1] * (1 - reverb_mix) + right_reverb * reverb_mix
    
    # Normalize
    max_val = np.max(np.abs(voice_stereo))
    if max_val > 0:
        voice_stereo = voice_stereo * (0.9 / max_val)
    
    return voice_stereo

def test_simplified_pineal():
    """
    Test simplificado - solo voz con Time-Stretch.
    """
    
    print("\n" + "=" * 80)
    print("🧘 PINEAL LIBERATION - SIMPLIFIED VERSION (Voice Only)")
    print("=" * 80)
    
    target_duration = 1800.0  # 30 minutes - Elite Performance
    sample_rate = 48000
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/pineal_simple_{timestamp}.wav"
    
    print(f"\n📋 Configuration:")
    print(f"   Mode: Voice-only with ambient processing")
    print(f"   Duration: {target_duration}s ({target_duration/60:.0f} minutes)")
    print(f"   Sample Rate: {sample_rate}Hz")
    print(f"   Output: {output_path}")
    
    script = create_pineal_script()
    
    import re
    pause_matches = re.findall(r'\[pausa de (\d+) segundos?\]', script)
    print(f"\n📝 Script: {len(pause_matches)} pauses, {sum(int(p) for p in pause_matches)}s total")
    
    # Create renderer
    print(f"\n🎙️ Generating Voice with Time-Stretch...")
    renderer = AudioRenderer(sample_rate=sample_rate)
    
    # Generate voice using the Time-Stretch system
    voice_audio = renderer._generate_cloud_voice(
        script,
        voice_id="TxGEqnHWrfWFTfGW9XjX",  # Marcus voice
        target_duration_sec=target_duration  # Time-Stretch activado
    )
    
    print(f"   ✅ Voice generated: {len(voice_audio)/sample_rate:.2f}s")
    
    # Add simple ambient processing
    processed_audio = add_simple_ambience(voice_audio, sample_rate)
    
    # Save
    print(f"\n💾 Saving to disk...")
    os.makedirs("storage", exist_ok=True)
    sf.write(output_path, processed_audio, sample_rate, subtype='PCM_24')
    
    # Validate
    info = sf.info(output_path)
    actual_duration = info.duration
    error = abs(actual_duration - target_duration)
    
    print(f"\n" + "=" * 80)
    print(f"📊 RESULTS")
    print("=" * 80)
    print(f"   File: {output_path}")
    print(f"   Size: {os.path.getsize(output_path) / 1_000_000:.2f} MB")
    print(f"   Duration: {actual_duration:.2f}s ({actual_duration/60:.2f} min)")
    print(f"   Error: {error:.2f}s ({error/target_duration*100:.3f}%)")
    
    if error < 0.5:
        print(f"\n   🎯 VERDICT: ✅ PERFECT")
        print(f"   Time-Stretch working flawlessly!")
        print(f"   🧘 Pineal liberation session ready for use")
    elif error < 1.0:
        print(f"\n   🎯 VERDICT: ✅ OPTIMAL")
    else:
        print(f"\n   🎯 VERDICT: ⚠️ NEEDS REVIEW")
    
    print("\n" + "=" * 80 + "\n")
    
    return error < 1.0

if __name__ == "__main__":
    print("\n🔮 SIMPLIFIED PINEAL LIBERATION TEST")
    print("   Bypassing Trance Engine for quick validation\n")
    
    success = test_simplified_pineal()
    sys.exit(0 if success else 1)
