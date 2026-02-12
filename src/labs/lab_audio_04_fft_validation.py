"""
LAB 04: VALIDACIÓN CIENTÍFICA (FFT)
Usa FFTValidator para analizar el archivo generado por Lab 02.
Debe confirmar L=200Hz, R=206Hz, Beat=6Hz.
"""

import os
import json
from src.audio.fft_validator import FFTValidator

INPUT_FILE = "outputs/audio_lab/lab02_binaural_theta_6hz.wav"
EXPECTED_BEAT = 6.0
TOLERANCE_HZ = 0.5

def run():
    print("--- LAB 04: VALIDACIÓN FFT ---")
    
    if not os.path.exists(INPUT_FILE):
        print(f"❌ FALLO: No existe {INPUT_FILE}. Ejecuta Lab 02 primero.")
        return

    validator = FFTValidator()
    report = validator.analyze(INPUT_FILE)
    
    # Imprimir Reporte
    print(json.dumps(report, indent=2))
    
    # Validaciones Automáticas
    if "binaural_analysis" in report:
        binaural = report["binaural_analysis"]
        detected_beat = binaural["beat_hz"]
        delta = abs(detected_beat - EXPECTED_BEAT)
        
        print(f"\n🔍 ANÁLISIS:")
        print(f"   > Detected Beat: {detected_beat:.4f} Hz")
        print(f"   > Expected Beat: {EXPECTED_BEAT} Hz")
        print(f"   > Delta: {delta:.4f} Hz")
        
        if delta <= TOLERANCE_HZ:
            print("\n✅ VALIDACIÓN CIENTÍFICA EXITOSA: El beat corresponde a Theta 6Hz.")
        else:
            print("\n❌ FALLO: El beat detectado no coincide con lo esperado.")
    else:
        print("\n❌ FALLO: No se detectó análisis binaural.")

if __name__ == "__main__":
    run()
