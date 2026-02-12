"""
LAB VOICE: CHATTERBOX EXPERIMENT
Prueba de concepto para verificar instalación y rendimiento de Chatterbox TTS.
"""

import time
import logging
import sys
import os

# Config log
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)
logger = logging.getLogger("LabChatterbox")

def run():
    print("--- LAB CHATTERBOX: PRUEBA DE RENDIMIENTO ---")
    
    
    try:
        print("1. Importando chatterbox (con Mock Perth)...")
        import sys
        from unittest.mock import MagicMock
        
        # MOCK PERTH: Fix para el paquete incorrecto de PyPI
        # Chatterbox necesita perth.PerthImplicitWatermarker
        if 'perth' in sys.modules:
            del sys.modules['perth']
        
        mock_perth = MagicMock()
        # Mock class
        class MockWatermarker:
            def __init__(self, *args, **kwargs): pass
            def __call__(self, audio, *args, **kwargs): return audio # Passthrough
            def watermark(self, audio, *args, **kwargs): return audio
            
        mock_perth.PerthImplicitWatermarker = MockWatermarker
        sys.modules['perth'] = mock_perth
        
        from chatterbox import ChatterboxTTS
        
        print("2. Inicializando Modelo (descarga de pesos inicial)...")
        
        # Uso de factory method obligatorio
        # device='cpu' para asegurar compatibilidad en esta prueba ninja
        cb = ChatterboxTTS.from_pretrained(device='cpu')
        
        text = "Hola. Soy la voz de tu subconsciente. Relájate profundamente."
        
        print(f"3. Generando audio para: '{text}'")
        start_t = time.time()
        
        # Synthesize returns audio data usually
        # Check API docs: usually .speak() or .synthesize()
        # Intentaremos synthesize que suele devolver array o audio object
        results = cb.generate(text)
        
        end_t = time.time()
        duration = end_t - start_t
        
        print(f"✅ Generación completada en {duration:.2f}s")
        
        # Guardar si es posible
        if results:
            print("Guardando output.wav...")
            # Asumimos que results tiene metodo save o es array
            # Si es lista de audio objects:
            if hasattr(results, 'save'):
                results.save("chatterbox_test.wav")
            elif isinstance(results, list) and len(results) > 0:
                 # A veces devuelve lista de resultados
                 if hasattr(results[0], 'save'):
                     results[0].save("chatterbox_test.wav")
            else:
                 print(f"Tipo de retorno desconocido: {type(results)}")

    except ImportError as e:
        print(f"❌ Error importando chatterbox: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"❌ Error en ejecución ({type(e).__name__}): {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run()
