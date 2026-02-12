"""
REALITY ENGINE - SESSION ENGINE
Controlador principal. Orquesta la creación de una sesión hipnótica completa.
"""

import os
import logging
from datetime import datetime

# Core Modules
from typing import Optional
from src.core.contracts import UserProfile, SessionPlan, MixPlan, SoundPlan, ScriptContext
from src.core.orchestrator import OrchestratorV1
from src.sonic.sonic_engine import SonicEngine
from src.sonic.mixplan_builder import MixPlanBuilder
from src.sonic.audio_renderer import AudioRenderer
from src.core.script_engine import ScriptEngine

# Configuración de Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("SessionEngine")

class SessionEngine:
    def __init__(self):
        self.orchestrator = OrchestratorV1()
        self.sonic_engine = SonicEngine()
        self.mix_parser = MixPlanBuilder()
        self.renderer = AudioRenderer()
        self.script_engine = ScriptEngine()
        logger.info("SessionEngine inicializado con todos los subsistemas.")
        

    def create_session(self, user: UserProfile, goal: str, output_path: str, context: ScriptContext = None, voice_seed_path: str = None, use_cloud_voice: bool = True, duration_sec: float = 1800.0):
        logger.info(f"--- INICIANDO MOTOR DE SESIONES para {user.name} ---")
        
        # 1. ORQUESTACIÓN
        session_plan = self.orchestrator.build_session_plan(user_profile=user, requested_duration_sec=duration_sec, requested_goal=goal)
        
        # 2. DISEÑO SONORO
        logger.info("2. Diseñando Paisaje Sonoro...")
        sound_plan = self.sonic_engine.build_sound_plan(session_plan, goal=goal)
        
        # 3. INGENIERÍA DE MEZCLA
        logger.info("3. Calculando Plan de Mezcla...")
        mix_plan = self.mix_parser.build_mixplan(session_plan, sound_plan)
        
        # 4. GENERACIÓN DE GUIÓN
        script_text = self.script_engine.build_script(user_profile=user, session_plan=session_plan, goal=goal, context=context)
        logger.info(f"📜 GUIÓN GENERADO ({len(script_text)} chars)")
        
        # 5. RENDERIZADO FÍSICO
        logger.info("4. Renderizando Audio Final (Chatterbox + DSP)...")
        self.renderer.render_mix(mix_plan, script_text, output_path, context=context, voice_seed_path=voice_seed_path, use_cloud_voice=use_cloud_voice, duration_sec=duration_sec)
        
        logger.info(f"✅ SESIÓN CREADA: {output_path}")
        return output_path
