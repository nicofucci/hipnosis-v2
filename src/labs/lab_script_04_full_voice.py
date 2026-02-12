"""
LAB SCRIPT 04: FULL VOICE INTEGRATION
Prueba de integración total: Plan -> Script -> Voice -> Mix -> Render.
Genera una sesión completa con voz (Mock o Real) y fondo binaural.
"""

import os
import sys
import logging
import soundfile as sf
import numpy as np

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)

from src.core.contracts import SessionPlan, UserProfile
from src.script.script_engine import ScriptEngine
from src.voice.voice_engine import VoiceEngine
from src.sonic.sonic_engine import SonicEngine
from src.sonic.mixplan_builder import MixPlanBuilder
from src.audio.render_engine import RenderEngine
from src.core.contracts import TrackSpec

INPUT_JSON = "outputs/phase1/plan_A_Anxiety.json"
OUTPUT_DIR = "outputs/sessions"
OUTPUT_WAV = "session_A_Anxiety_FULL.wav"
TEMP_VOICE_DIR = "outputs/temp_voice"

def run():
    print("--- LAB SCRIPT 04: FULL INTEGRATION ---")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(TEMP_VOICE_DIR, exist_ok=True)
    
    # 1. Cargar Plan & User Simulation
    if not os.path.exists(INPUT_JSON):
        print(f"❌ Error: {INPUT_JSON} not found.")
        return
        
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        plan = SessionPlan.model_validate_json(f.read())
        
    user = UserProfile(
        id="integration_user", name="Ana", clinical_flags=["anxiety"], recents=[]
    )
    
    # 2. Generar Script
    print("2️⃣ Generando Guion...")
    script_engine = ScriptEngine()
    draft = script_engine.build_script(plan, user, goal="anxiety")
    print(f"   > {len(draft.segments)} segmentos generados.")
    
    # 3. Generar Voz (Voice Engine)
    print("3️⃣ Generando Voz (VoiceEngine)...")
    voice_engine = VoiceEngine() # Auto-detects Mock vs Piper
    
    voice_tracks = []
    
    # Lógica de scheduling simple:
    # Concatenar segmentos uno tras otro.
    # TODO: Sincronizar con fases reales del Plan.
    # Por simplicidad del Lab, asumimos que el script llena las fases.
    # Pero si el audio es corto, habrá silencio al final de la fase?
    # O ignoramos fases y solo ponemos voz secuencial?
    # Mejor: Respetar fases. 
    # Mapear segmentos a fases.
    
    current_ms = 0
    phase_map = {p.name: p for p in plan.phases}
    # Trackeamos inicio de fases
    phase_start_ms = {}
    accum = 0
    for p in plan.phases:
        phase_start_ms[p.name] = accum
        accum += (p.duration_sec * 1000)
    
    # Cursor por fase
    phase_cursors = {p.name: phase_start_ms[p.name] for p in plan.phases}
    
    for i, seg in enumerate(draft.segments):
        # Renderizar
        audio = voice_engine.render_segment(seg)
        # Guardar temporal
        filename = f"voice_{i:03d}_{seg.tags.get('phase', 'unk')}.wav"
        filepath = os.path.join(TEMP_VOICE_DIR, filename)
        sf.write(filepath, audio, 48000, subtype='FLOAT')
        
        # Calcular tiempo de inicio
        phase_name = seg.tags.get('phase')
        start_time = 0
        
        if phase_name and phase_name in phase_cursors:
            start_time = phase_cursors[phase_name]
            # Avanzar cursor
            duration_ms = (len(audio) / 48000) * 1000
            phase_cursors[phase_name] += duration_ms
        else:
            # Fallback secuencial global si no hay fase
            start_time = current_ms
            current_ms += (len(audio) / 48000) * 1000
            
        # Crear TrackSpec
        track = TrackSpec(
            type='voice',
            source_type='file',
            source_ref=f"file:{filepath}",
            start_ms=int(start_time),
            gain_db=-3.0, # Voz presente
            pan=0.0,
            loop=False,
            duck_group=0 # Grupo 0 = Voice (Trigger ducking on others)
        )
        voice_tracks.append(track)
        
    print(f"   > {len(voice_tracks)} pistas de voz creadas.")

    # 4. Generar Fondo (Sonic + Mix)
    print("4️⃣ Generando Background Mix...")
    sonic = SonicEngine()
    sound_plan = sonic.build_sound_plan(plan)
    
    builder = MixPlanBuilder()
    mix_plan = builder.build_mixplan(plan, sound_plan)
    
    # Integrar Voz en MixPlan
    # mix_plan.tracks es lista, extendemos
    mix_plan.tracks.extend(voice_tracks)
    
    # 5. Renderizar Final
    print("5️⃣ Renderizando Sesión Completa...")
    render = RenderEngine()
    
    # Duración total real (suma de fases del plan)
    total_sec = sum(p.duration_sec for p in plan.phases)
    
    # Truncar para lab si es muy largo
    if total_sec > 120:
        print(f"   ⚠️ Truncando a 120s para prueba rápida (Plan solicita {total_sec}s)")
        total_sec = 120.0
        
    audio_final = render.render_mix(mix_plan, total_sec)
    
    out_path = os.path.join(OUTPUT_DIR, OUTPUT_WAV)
    render.export_wav(audio_final, out_path)
    print(f"✅ Sesión guardada en: {out_path}")

if __name__ == "__main__":
    run()
