"""
REALITY ENGINE - ORCHESTRATOR V1
Núcleo lógico para la construcción determinista de sesiones de hipnosis.
Integra perfiles de seguridad, selección de templates y validación de políticas.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import time
import random
import logging
import hashlib
from datetime import datetime, timezone
from typing import Optional, List
from uuid import uuid4

from src.core.contracts import (
    UserProfile, 
    SessionPlan, 
    SafetyProfile, 
    PolicyDecision, 
    Phase, 
    BrainwaveTarget
)
from src.core.session_templates import TemplateLibrary
from src.core.safety_engine import SafetyEngine
from src.core.safety_types import BrainwaveBand, SessionConstraints

# Configuración de Logging
logger = logging.getLogger("RealityOrchestrator")
logger.setLevel(logging.INFO)

# --- EXCEPCIONES PERSONALIZADAS ---

class OrchestratorError(Exception):
    """Clase base para errores del orquestador."""
    pass

class InvalidDurationError(OrchestratorError):
    """La duración solicitada está fuera de los límites permitidos."""
    pass

class TemplateNotFoundError(OrchestratorError):
    """No se encontró un template adecuado para los criterios."""
    pass

class PolicyError(OrchestratorError):
    """La sesión fue rechazada por el motor de políticas de seguridad."""
    pass

# --- CLASE PRINCIPAL ---

class OrchestratorV1:
    """
    Orquestador V1: Constructor de Planes de Sesión.
    
    Responsabilidades:
    1. Validar inputs (duración, perfil).
    2. Ejecutar Gating de Seguridad (Policy Engine).
    3. Seleccionar el mejor Template (Session Engine).
    4. Fusionar restricciones de seguridad con la estructura del template.
    5. Generar un SessionPlan inmutable y determinista.
    """

    def __init__(self):
        self.template_library = TemplateLibrary()
        self.safety_engine = SafetyEngine()
        self.policy_version = "1.1.4-strict"

    def build_session_plan(
        self,
        user_profile: UserProfile,
        requested_duration_sec: int,
        requested_goal: str | None = None,
        seed: int | None = None
    ) -> SessionPlan:
        """
        Construye un SessionPlan determinista y validado.
        
        Args:
            user_profile: Perfil completo del usuario.
            requested_duration_sec: Duración en segundos (60 - 7200).
            requested_goal: Intención (ej: "ansiedad", "dormir"). Opciónal.
            seed: Semilla para generación determinista. Si es None, se deriva.
        
        Returns:
            SessionPlan: Objeto validado listo para renderizar.
            
        Raises:
            InvalidDurationError: Si la duración es inválida.
            PolicyError: Si el perfil de seguridad bloquea la sesión.
        """
        # 1. Validación Básica de Inputs
        if not (60 <= requested_duration_sec <= 7200):
            msg = f"Duración solicitada inválida: {requested_duration_sec}s. Debe estar entre 60s y 7200s."
            logger.error(msg)
            raise InvalidDurationError(msg)

        # 2. Determinismo
        # Si no hay seed, derivamos una estable basada en usuario + duración + versión
        if seed is None:
            seed_str = f"{user_profile.id}:{requested_duration_sec}:{self.policy_version}"
            # Usar SHA256 para estabilidad entre plataformas/ejecuciones
            seed = int(hashlib.sha256(seed_str.encode('utf-8')).hexdigest()[:8], 16)
        
        rnd = random.Random(seed)
        
        # 3. Proyección de Seguridad (UserProfile -> SafetyProfile)
        # Convertimos tipos si es necesario. contracts.SafetyProfile espera clinical_flags como List[str]
        # pero para el SafetyEngine necesitamos que sean compatibles.
        # Aquí asumimos que los strings coinciden con los Enums de safety_types.
        safety_profile = SafetyProfile(
            user_id=user_profile.id,
            clinical_flags=user_profile.clinical_flags, # Paso directo de strings
            recent_sessions_count=len(user_profile.recents)
        )
        
        # Nota: SafetyEngine espera safety_types.SafetyProfile, pero contracts define otro DTO.
        # Dado que unificamos (o debimos unificar), necesitamos asegurar compatibilidad.
        # En el paso anterior, contracts.SafetyProfile es una proyección simple.
        # SafetyEngine usa safety_types.SafetyProfile que tiene más campos.
        # Creamos el objeto nativo del SafetyEngine para el chequeo.
        from src.core.safety_types import SafetyProfile as EngineSafetyProfile
        
        engine_profile = EngineSafetyProfile(
            user_id=user_profile.id,
            clinical_flags=[f for f in user_profile.clinical_flags] # Casting implícito a Enum si coincide str
        )

        # 4. Policy Engine: Gating
        constraints: SessionConstraints = self.safety_engine.gate_session_parameters(engine_profile)
        
        audit_decisions: List[PolicyDecision] = []
        
        # Registramos la decisión de gating
        audit_decisions.append(PolicyDecision(
            rule_id="safety_gating_v1",
            reason=constraints.reason or "Gating check completed",
            field_modified="allowed",
            value_before=None,
            value_after=constraints.allowed
        ))

        if not constraints.allowed:
            logger.warning(f"Sesión bloqueada por política de seguridad. User: {user_profile.id}. Razón: {constraints.reason}")
            raise PolicyError(f"Sesión no permitida: {constraints.reason}")

        # 5. Selección de Template
        # Usamos el objetivo solicitado o "general" por defecto
        target_goal = requested_goal or "general"
        
        try:
            # La librería selecciona basándose en lógica heurística
            template = self.template_library.select_best_template(engine_profile, target_goal)
        except Exception as e:
            logger.error(f"Error seleccionando template: {e}")
            raise TemplateNotFoundError("No se pudo seleccionar un template válido para este perfil.")

        selection_reason = f"Goal '{target_goal}' matched template tags {template.tags}"
        
        # 6. Generación de Estructura (Física)
        # Ajustamos duración al límite de seguridad si es necesario
        final_duration = min(requested_duration_sec, constraints.max_duration_sec)
        
        if final_duration < requested_duration_sec:
            audit_decisions.append(PolicyDecision(
                rule_id="safety_max_duration",
                reason="Duration capped by safety profile",
                field_modified="duration_sec",
                value_before=requested_duration_sec,
                value_after=final_duration
            ))
            
        raw_phases = template.generate_structure(final_duration)
        
        # 7. Obtención de Física (Brainwaves)
        base_physics, default_entrainment = template.get_physics()
        
        # Validar BrainwaveTarget contra Constraints
        final_target = base_physics
        final_entrainment = default_entrainment
        safety_modulations = []

        # Lógica simple: Si el target es Theta pero max es Alpha, degradamos.
        # Esto requiere comparar bandas. Definamos jerarquía simple: Beta > Alpha > Theta > Delta
        band_hierarchy = {BrainwaveBand.BETA: 4, BrainwaveBand.ALPHA: 3, BrainwaveBand.THETA: 2, BrainwaveBand.DELTA: 1}
        
        target_level = band_hierarchy.get(base_physics.band, 3)
        limit_level = band_hierarchy.get(constraints.max_depth, 1) 
        
        # Nota: Constraints.max_depth define la profundidad MÁXIMA (nivel más bajo numérico, e.g. Delta=1 es más profundo).
        # Corrección: "Max Depth" usualmente significa "No ir más profundo que X". 
        # Si permitido es Alpha(3), no puedo ir a Theta(2). O sea, si target < limit, clamp to limit.
        
        if target_level < limit_level:
            # Estamos yendo demasiado profundo (ej: Target Theta(2) < Limit Alpha(3))
            # Forzamos Alpha
            old_band = final_target.band
            final_target = BrainwaveTarget(hz=10.0, band=constraints.max_depth.value) # Fallback conservador a 10Hz/Alpha
            
            audit_decisions.append(PolicyDecision(
                rule_id="safety_depth_limit",
                reason=f"Depth restrained from {old_band} to {constraints.max_depth.value}",
                field_modified="brainwave_target",
                value_before=old_band,
                value_after=constraints.max_depth.value
            ))
            safety_modulations.append(f"Depth_Clamp:{old_band}->{constraints.max_depth.value}")

        # Validar Frecuencias Prohibidas (Entrainment)
        # Si 'binaural' o 'isochronic' están prohibidos
        # constraints.prohibited_frequencies es lista de strings. Asumimos chequeo simple.
        # Mapeamos modo a posible prohibición.
        if final_entrainment == 'binaural' and ("Binaural_Beats" in constraints.prohibited_frequencies or "Seizure_Risk" in constraints.prohibited_frequencies):
             final_entrainment = 'none'
             audit_decisions.append(PolicyDecision(
                rule_id="safety_no_binaural",
                reason="Binaural beats prohibited for this profile",
                field_modified="entrainment_mode",
                value_before="binaural",
                value_after="none"
            ))
             safety_modulations.append("Entrainment_Disabled")

        # 8. Construcción del Plan
        plan = SessionPlan(
            # Audit
            template_id=template.id,
            template_version=template.version,
            selection_reason=selection_reason,
            policy_set_version=self.policy_version,
            
            # Estructura
            phases=raw_phases,
            
            # Física
            brainwave_target=final_target,
            entrainment_mode=final_entrainment,
            
            # Auditoría Detallada
            policy_decisions=audit_decisions,
            safety_modulations_applied=safety_modulations,
            
            # Meta
            generated_at=datetime.now(timezone.utc)
        )
        
        # Hash se calcula automáticamente en post-init validator de SessionPlan
        
        logger.info(f"Plan generado - ID: {plan.session_id} - Hash: {plan.plan_hash[:8]} - User: {user_profile.id}")
        return plan

# --- SELF TEST (Ejecución Directa) ---

if __name__ == "__main__":
    print("--- INICIANDO SELF-TEST DE ORCHESTRATOR V1 ---")
    
    # 1. Crear Perfil Mock
    mock_user = UserProfile(
        id="test_user_001",
        name="Test Subject",
        clinical_flags=["anxiety"], # Esto debería disparar Gating a Alpha
        recents=[]
    )
    
    orchestrator = OrchestratorV1()
    
    try:
        print(f"Generando plan para usuario: {mock_user.id} (Flags: {mock_user.clinical_flags})")
        
        # Solicitamos duración larga (40 min) para probar clamping de ansiedad (max 20 min)
        # Solicitamos 'sleep' que es Delta, para ver si Anxiety (max Alpha) lo bloquea/modifica.
        plan = orchestrator.build_session_plan(
            user_profile=mock_user, 
            requested_duration_sec=2400, # 40 min
            requested_goal="sleep" # Intenta Delta
        )
        
        print("\n✅ PLAN GENERADO EXITOSAMENTE")
        print(f"Session ID: {plan.session_id}")
        print(f"Plan Hash:  {plan.plan_hash}")
        print(f"Template:   {plan.template_id}")
        print(f"Entrainment:{plan.entrainment_mode}")
        print(f"Target Band:{plan.brainwave_target.band} ({plan.brainwave_target.hz} Hz)")
        
        print("\n🔍 AUDITORÍA DE POLÍTICAS:")
        for decision in plan.policy_decisions:
            print(f" - [{decision.rule_id}] {decision.reason} ({decision.value_before} -> {decision.value_after})")
            
        print("\n📝 MODULACIONES DE SEGURIDAD:")
        print(plan.safety_modulations_applied)
        
        print("\n⏱️ FASES:")
        for p in plan.phases:
            print(f" - {p.name}: {p.duration_sec}s (Intensidad {p.intensity})")
            
        # Verificar integridad del hash
        recalc = plan.compute_plan_hash()
        print(f"\nHash Check: {'OK' if recalc == plan.plan_hash else 'FAIL'}")
        
    except Exception as e:
        print(f"\n❌ ERROR EN GENERACIÓN: {e}")
        import traceback
        traceback.print_exc()
