"""
REALITY SERVER - PIPELINE SERVICE
Orquestador maestro de la generación de sesiones.
Coordina: Orchestrator -> Script -> Voice -> Sonic -> Render.

IDIOMA: ESPAÑOL.
"""

import os
import hashlib
import logging
import soundfile as sf
from typing import Optional

from src.core.orchestrator import OrchestratorV1
from src.core.contracts import UserProfile, SessionPlan, TrackSpec, BrainwaveTarget
from src.script.script_engine import ScriptEngine
from src.voice.voice_engine import VoiceEngine
from src.sonic.sonic_engine import SonicEngine
from src.sonic.mixplan_builder import MixPlanBuilder
from src.audio.render_engine import RenderEngine
from src.audio.fft_validator import FFTValidator
from src.server.api_models import SessionResponse, ArtifactInfo, AuditInfo

logger = logging.getLogger("PipelineService")
logger.setLevel(logging.INFO)

class PipelineService:
    def __init__(self):
        self.orchestrator = OrchestratorV1()
        self.script_engine = ScriptEngine()
        self.voice_engine = VoiceEngine()
        self.sonic_engine = SonicEngine()
        self.mix_builder = MixPlanBuilder()
        self.render_engine = RenderEngine()
        self.validator = FFTValidator()
        
        # Paths relative to project root
        self.SESSION_DIR = "outputs/sessions"
        self.TEMP_VOICE_DIR = "outputs/temp_voice"
        
        os.makedirs(self.SESSION_DIR, exist_ok=True)
        os.makedirs(self.TEMP_VOICE_DIR, exist_ok=True)

    def generate_session(self, 
                         user_profile: UserProfile, 
                         goal: str, 
                         duration_sec: int, 
                         seed: Optional[int] = None,
                         render_max_sec: Optional[int] = None) -> SessionResponse:
        """
        Ejecuta el pipeline completo de generación de sesión.
        """
        logger.info(f"Iniciando Pipeline para Usuario: {user_profile.name}, Goal: {goal}")
        
        # 1. ORCHESTRATOR -> SessionPlan
        plan = self.orchestrator.build_session_plan(
            user_profile, duration_sec, goal, seed
        )
        session_id = plan.session_id
        logger.info(f"Plan Generado: {session_id}")
        
        # 2. SCRIPT ENGINE -> ScriptDraft
        draft = self.script_engine.build_script(plan, user_profile, goal)
        logger.info(f"Guion Generado: {len(draft.segments)} segmentos")
        
        # 3. VOICE ENGINE -> WAV Segments
        # Preparar directorio temporal para esta sesión
        session_voice_dir = os.path.join(self.TEMP_VOICE_DIR, session_id)
        os.makedirs(session_voice_dir, exist_ok=True)
        
        # Estructura para almacenar mapeo de tracks de voz
        voice_tracks = []
        
        # Timing cursor (simplificado)
        # Idealmente el ScriptSegment debería tener 'start_time_ms' absoluto calculado por ScriptEngine
        # o usamos fases para ubicar.
        # Por ahora: Secuencial ajustado a fases.
        
        phase_map = {p.name: p for p in plan.phases}
        phase_cursors = {}
        accum = 0
        for p in plan.phases:
            phase_cursors[p.name] = accum
            accum += (p.duration_sec * 1000)
            
        current_global_ms = 0
            
        for i, seg in enumerate(draft.segments):
            # Renderizar Audio
            audio_data = self.voice_engine.render_segment(seg)
            
            # Guardar archivo relativo
            filename = f"voice_{i:03d}.wav"
            rel_path = os.path.join(session_voice_dir, filename) # outputs/temp_voice/...
            # Normalizamos path separator para RenderEngine (file:...)
            rel_path_fwd = rel_path.replace("\\", "/")
            
            sf.write(rel_path, audio_data, 48000, subtype='FLOAT')
            
            # Calcular posición
            start_ms = 0
            phase_name = seg.tags.get('phase')
            
            if phase_name and phase_name in phase_cursors:
                 start_ms = int(phase_cursors[phase_name])
                 # Avanzar cursor de fase
                 duration_ms = (len(audio_data) / 48000) * 1000
                 phase_cursors[phase_name] += duration_ms
            else:
                 start_ms = current_global_ms
                 current_global_ms += (len(audio_data) / 48000) * 1000
                 
            # Crear TrackSpec
            track = TrackSpec(
                type='voice',
                source_type='file',
                source_ref=f"file:{rel_path_fwd}",
                start_ms=start_ms,
                gain_db=-3.0,
                pan=0.0,
                loop=False,
                duck_group=0
            )
            voice_tracks.append(track)
            
        # 4. SONIC ENGINE -> SoundPlan
        sound_plan = self.sonic_engine.build_sound_plan(plan)
        
        # 5. MIXPLAN BUILDER -> MixPlan
        mix_plan = self.mix_builder.build_mixplan(plan, sound_plan)
        
        # Inyectar Voz
        mix_plan.tracks.extend(voice_tracks)
        
        # 6. RENDER ENGINE -> Final WAV
        total_render_sec = sum(p.duration_sec for p in plan.phases)
        
        # Truncado para pruebas
        if render_max_sec and render_max_sec < total_render_sec:
            logger.warning(f"Truncando render a {render_max_sec}s")
            total_render_sec = float(render_max_sec)
        
        final_wav_path = os.path.join(self.SESSION_DIR, f"{session_id}.wav")
        
        final_audio = self.render_engine.render_mix(mix_plan, total_render_sec)
        self.render_engine.export_wav(final_audio, final_wav_path)
        
        # 7. VALIDATION -> FFT Report
        validator = self.validator
        report = validator.analyze(final_wav_path)
        
        # Guardar FFT report
        import json
        fft_path = final_wav_path.replace(".wav", ".fft.json")
        with open(fft_path, 'w', encoding='utf-8') as f:
            # Convert numpy types in report?
            # FFTValidator ya devuelve tipos nativos (listas de floats) mayormente.
            # Aseguramos serialización
            json.dump(report, f, indent=2, sort_keys=True) # default=str si falla
            
        # 8. HASHING
        sha256 = self._compute_file_hash(final_wav_path)
        
        # 9. RESPONSE
        artifact = ArtifactInfo(
            wav_path=final_wav_path.replace("\\", "/"),
            duration_sec=total_render_sec,
            sha256=sha256
        )
        
        audit = AuditInfo(
            policy_decisions=[str(d) for d in plan.policy_decisions],
            safety_modulations=[str(m) for m in plan.safety_modulations_applied]
        )
        
        return SessionResponse(
            session_id=session_id,
            plan_hash=plan.plan_hash,
            artifact=artifact,
            audit=audit
        )

    def _compute_file_hash(self, path: str) -> str:
        sha = hashlib.sha256()
        with open(path, 'rb') as f:
            while chunk := f.read(8192):
                sha.update(chunk)
        return sha.hexdigest()
