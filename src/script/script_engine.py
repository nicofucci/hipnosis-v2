"""
REALITY ENGINE - SCRIPT ENGINE
Motor de ensamblaje de guiones terapéuticos deterministas.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import logging
import hashlib
from typing import List
from datetime import datetime

from src.core.contracts import (
    SessionPlan, 
    UserProfile, 
    ScriptDraft, 
    ScriptSegment
)
from src.script.script_templates import ScriptLibrary
from src.script.script_validator import ScriptValidator

logger = logging.getLogger("ScriptEngine")
logger.setLevel(logging.INFO)

class ScriptEngine:
    """Motor de generación de guiones."""
    
    def __init__(self):
        self.library = ScriptLibrary
        self.validator = ScriptValidator()
        self.words_per_minute = 130 # Estándar hipnótico lento

    def build_script(self, plan: SessionPlan, user: UserProfile, goal: str = "general") -> ScriptDraft:
        """
        Construye un ScriptDraft completo basado en el plan y perfil.
        """
        logger.info(f"Generando Script para SessionID: {plan.session_id}")
        
        segments: List[ScriptSegment] = []
        
        # 1. Iterar Fases del Plan
        for phase in plan.phases:
            # Mapeo simple: Phase Name -> Template Key
            # En un sistema real, esto sería más sofisticado (tags match).
            # Por ahora usamos lógica determinista simple basada en nombre de fase.
            
            phase_type = phase.name.lower() # 'induction', 'deepener', etc.
            
            # Selección de Template
            lines = []
            if "induction" in phase_type:
                lines = self.library.get_template("induction", "progressive_relaxation")
            elif "deepener" in phase_type:
                lines = self.library.get_template("deepener", "countdown_10_1")
            elif "therapy" in phase_type:
                # Intentar matchear goal
                key = "general_wellbeing"
                if "anxiety" in goal.lower() or "ansiedad" in goal.lower():
                    key = "anxiety_release"
                elif "sleep" in goal.lower() or "dormir" in goal.lower():
                    key = "sleep_induction"
                
                lines = self.library.get_template("therapy", key)
            elif "awakening" in phase_type or "wake" in phase_type:
                # Si goal es sleep, usamos sleep handoff
                if "sleep" in goal.lower() or "dormir" in goal.lower():
                    lines = self.library.get_template("awakening", "sleep_handoff")
                else:
                    lines = self.library.get_template("awakening", "standard_wake")
            else:
                # Fallback o fase de transición
                pass

            # 2. Procesar Líneas
            for line in lines:
                # Inyección de Variables
                text_processed = line.format(
                    name=user.name,
                    goal=goal
                )
                
                # Estimación de Tiempo
                word_count = len(text_processed.split())
                # (Palabras / WPM) * 60 * 1000 = ms
                est_ms = int((word_count / self.words_per_minute) * 60 * 1000)
                # Añadir padding por pausas naturales
                est_ms += 1500 
                
                seg = ScriptSegment(
                    text=text_processed,
                    timing_est_ms=est_ms,
                    tags={"phase": phase.name}
                )
                segments.append(seg)
                
        # 3. Ensamblar Draft
        draft = ScriptDraft(
            session_id=plan.session_id,
            segments=segments,
            policy_set_version=plan.policy_set_version
        )
        
        # 4. Validar
        is_valid, errors = self.validator.validate(draft)
        if not is_valid:
            logger.error(f"Script Validation Failed: {errors}")
            # En modo estricto podríamos lanzar excepción.
            # Por ahora loggeamos.
            
        return draft
