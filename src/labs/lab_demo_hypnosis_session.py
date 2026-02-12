"""
LAB DEMO: SESIÓN REAL DE HIPNOSIS (VOZ + BINARURAL)
Genera una mini sesión completa y guarda un WAV listo para escuchar.
"""

import os
import logging

from src.core.contracts import UserProfile
from src.core.orchestrator import OrchestratorV1
from src.script.script_engine import ScriptEngine
from src.voice.voice_engine import VoiceEngine
from src.sonic.sonic_engine import SonicEngine
from src.sonic.mixplan_builder import MixPlanBuilder
from src.audio.render_engine import RenderEngine

logging.basicConfig(level=logging.INFO)

OUTPUT_DIR = "outputs/demo"
OUTPUT_WAV = "demo_hypnosis_session.wav"

def run():
    print("\n🧠⚡ GENERANDO SESIÓN DE HIPNOSIS REALITY ENGINE...\n")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Perfil de prueba
    user = UserProfile(
        id="nico_demo",
        name="Nico",
        clinical_flags=["anxiety"],
        recents=[]
    )

    # 2. ORQUESTADOR → PLAN
    orchestrator = OrchestratorV1()
    plan = orchestrator.build_session_plan(
        user_profile=user,
        requested_duration_sec=180,  # 3 minutos
        requested_goal="relajacion profunda"
    )

    print("✅ Plan creado")

    # 3. SCRIPT ENGINE → GUIÓN
    script_engine = ScriptEngine()
    script = script_engine.build_script(plan, user, goal="relajacion")

    print(f"✅ Guion generado ({len(script.segments)} segmentos)")

    # 4. VOICE ENGINE → VOZ
    voice_engine = VoiceEngine()
    voice_tracks = []

    temp_voice_dir = os.path.join(OUTPUT_DIR, "voice")
    os.makedirs(temp_voice_dir, exist_ok=True)

    current_ms = 0

    for i, seg in enumerate(script.segments):
        audio = voice_engine.render_segment(seg)

        path = os.path.join(temp_voice_dir, f"voice_{i:03}.wav")
        from soundfile import write
        write(path, audio, 48000, subtype="FLOAT")

        voice_tracks.append((path, current_ms, -3.0))
        current_ms += int(len(audio) / 48000 * 1000)

    print("✅ Voz generada")

    # 5. SONIC ENGINE → DISEÑO SONORO
    sonic = SonicEngine()
    sound_plan = sonic.build_sound_plan(plan)

    builder = MixPlanBuilder()
    mix_plan = builder.build_mixplan(plan, sound_plan)

    # Inyectar voz en el mix
    from src.core.contracts import TrackSpec

    for path, start_ms, gain in voice_tracks:
        mix_plan.tracks.append(
            TrackSpec(
                type="voice",
                source_type="file",
                source_ref=f"file:{path}",
                start_ms=start_ms,
                gain_db=gain,
                pan=0.0,
                loop=False,
                duck_group=0
            )
        )

    # 6. RENDER FINAL
    render = RenderEngine()
    total_sec = 120  # 2 minutos para demo rápida

    audio = render.render_mix(mix_plan, total_sec)

    out_path = os.path.join(OUTPUT_DIR, OUTPUT_WAV)
    render.export_wav(audio, out_path)

    print("\n🎧 SESIÓN GENERADA:")
    print(out_path)
    print("\n👉 PONTE AURICULARES. RESPIRA. ESCUCHA.\n")

if __name__ == "__main__":
    run()
