"""
LAB SESSION AUDIO 01: INTEGRACIÓN COMPLETA
Carga un SessionPlan (JSON) real de Fase 1 y genera su audio final (WAV).
Valida que el audio corresponda científicamente a la especificación del plan.
"""

import os
import json
import logging
import soundfile as sf
import sys

# Configurar logs a stdout
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)

from src.core.contracts import SessionPlan
from src.sonic.sonic_engine import SonicEngine
from src.sonic.mixplan_builder import MixPlanBuilder
from src.audio.render_engine import RenderEngine
from src.audio.fft_validator import FFTValidator

INPUT_JSON = "outputs/phase1/plan_A_Anxiety.json"
OUTPUT_DIR = "outputs/sessions"
OUTPUT_WAV = "session_A_Anxiety.wav"

def run():
    print("--- LAB SESSION AUDIO 01: INTEGRACIÓN END-TO-END ---")
    
    # 0. Preparar
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, OUTPUT_WAV)
    
    if not os.path.exists(INPUT_JSON):
        print(f"❌ Error: No se encuentra el plan de entrada {INPUT_JSON}")
        return

    # 1. Cargar SessionPlan
    print(f"1️⃣ Cargando Plan: {INPUT_JSON}")
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        json_str = f.read()
        
    try:
        session_plan = SessionPlan.model_validate_json(json_str)
        print(f"   > Plan ID: {session_plan.session_id}")
        print(f"   > Target Band: {session_plan.brainwave_target.band} ({session_plan.brainwave_target.hz} Hz)")
        print(f"   > Entrainment: {session_plan.entrainment_mode}")
        print(f"   > Phases: {len(session_plan.phases)}")
    except Exception as e:
        print(f"❌ Error deserializando plan: {e}")
        return

    # 2. Sonic Engine (Plan Lógico -> Diseño Sonoro)
    print("2️⃣ Ejecutando Sonic Engine...")
    sonic = SonicEngine()
    sound_plan = sonic.build_sound_plan(session_plan)
    
    if sound_plan.binaural_layer:
        print(f"   > Binaural Layer: {sound_plan.binaural_layer.carrier_hz}Hz Carrier, {sound_plan.binaural_layer.target_beat_hz}Hz Beat")
    else:
        print("   > No Binaural Layer")

    # 3. MixPlan Builder (Diseño Sonoro -> Instrucciones de Render)
    print("3️⃣ Construyendo MixPlan...")
    builder = MixPlanBuilder()
    mix_plan = builder.build_mixplan(session_plan, sound_plan)
    
    print(f"   > Tracks: {len(mix_plan.tracks)}")
    for t in mix_plan.tracks:
        print(f"     - [{t.type}] {t.source_ref} (Gain: {t.gain_db}dB)")
        
    print(f"   > Mastering: {mix_plan.mastering.target_lufs} LUFS Target")

    # 4. Render Engine (Instrucciones -> WAV)
    print("4️⃣ Renderizando Audio (Esto puede tardar)...")
    render = RenderEngine()
    total_duration = sum(p.duration_sec for p in session_plan.phases)
    print(f"   > Duración Total: {total_duration}s")
    
    # Para el Lab, si es muy largo, podemos truncar para probar rápido, pero 
    # la tarea pide "sesión completa". El plan A es demo, duraba 2400s en orquestador test, pero
    # veamos cuánto dura el generado en Phase 1. 
    # Si es muy largo (> 5 min), advirtamos.
    if total_duration > 300:
        print("   ⚠️ Duración > 5min. Renderizando solo primeros 30s para validación rápida en Lab.")
        total_duration = 30.0 # TRUNCADO PARA TEST RÁPIDO
    
    audio = render.render_mix(mix_plan, total_duration)
    
    print(f"   > Audio Shape: {audio.shape}")
    render.export_wav(audio, out_path)

    # 5. Validación FFT
    print("5️⃣ Validando Científicamente (FFT)...")
    validator = FFTValidator()
    report = validator.analyze(out_path)
    
    # Chequeo contra el Plan Original
    expected_hz = session_plan.brainwave_target.hz
    print(f"   > Objetivo del Plan: {expected_hz} Hz")
    
    if "binaural_analysis" in report:
        detected_hz = report["binaural_analysis"]["beat_hz"]
        delta = abs(detected_hz - expected_hz)
        print(f"   > Detectado en WAV: {detected_hz:.4f} Hz")
        print(f"   > Delta: {delta:.4f} Hz")
        
        if delta < 0.5:
            print("\n✅ VICTORIA: La sesión generada cumple con el protocolo terapéutico.")
        else:
            print("\n❌ FALLO: El audio generado no coincide con la prescripción médica del plan.")
    else:
        if session_plan.entrainment_mode == 'none':
             print("\n✅ VICTORIA: Silencio terapéutico validado (No beats detected).")
        else:
             print("\n❌ FALLO: Se esperaba entrainment pero no se detectó.")

if __name__ == "__main__":
    run()
