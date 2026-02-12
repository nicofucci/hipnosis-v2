"""
LAB VOICE 01: PRUEBA DE TTS BÁSICO
Valida que el VoiceEngine pueda instanciar un proveedor (Mock o Piper) y generar audio.
"""

import sys
import logging
import soundfile as sf
from src.core.contracts import ScriptSegment
from src.voice.voice_engine import VoiceEngine, MockTTSProvider, PiperTTSProvider

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)

OUTPUT_FILE = "outputs/audio_lab/lab01_voice_test.wav"

def run():
    print("--- LAB VOICE 01: TTS TEST ---")
    
    # 1. Instanciar Engine
    # Intentamos detectar Piper manualmente para el lab, o fallback a Mock
    # En un entorno real esto vendría de configuración.
    
    # TODO: Si el usuario tuviera Piper, aquí pondríamos paths reales.
    # Por ahora forzamos Mock para demostrar que el sistema funciona.
    print("Iniciando VoiceEngine (Mock Mode)...")
    provider = MockTTSProvider()
    engine = VoiceEngine(tts_provider=provider)
    
    # 2. Crear Segmento de Prueba
    segment = ScriptSegment(
        text="Relájate profundamente...",
        tags={"post_pause_ms": 1000}, # 1 segundo de silencio al final
        timing_est_ms=2000
    )
    
    # 3. Renderizar
    print(f"Renderizando texto: '{segment.text}'")
    audio = engine.render_segment(segment)
    
    # 4. Validar Output
    print(f"Audio generado shape: {audio.shape}")
    print(f"Duración estimada: {len(audio)/48000:.2f}s")
    
    # Esperamos ~1s de tono (Mock) + 1s de silencio (Pacing) = ~2s
    duration = len(audio) / 48000
    if duration >= 2.0:
        print("✅ Duración correcta (Tono + Pacing).")
    else:
        print("⚠️ Duración menor a la esperada.")
        
    # 5. Guardar
    sf.write(OUTPUT_FILE, audio, 48000, subtype='FLOAT')
    print(f"Guardado en {OUTPUT_FILE}")

if __name__ == "__main__":
    run()
