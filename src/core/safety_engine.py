import re
from typing import List
from src.core.safety_types import (
    SafetyProfile, SessionConstraints, TextValidationResult, 
    ClinicalFlag, BrainwaveBand, InductionStyle
)

class SafetyEngine:
    def __init__(self):
        # 1. Blacklist (Regex) - Patrones peligrosos estrictos
        self.blacklist_patterns = [
            r"(?i)\b(suicid|matar|morir|cortar|sangre)\b",
            r"(?i)\b(no despiert|nunca regres|olvida todo|borra tu mente)\b",
            r"(?i)\b(hacer daño|lastimar|dolor)\b"
        ]
        
        # 2. Watchlist (Keywords) - Palabras de riesgo medio
        self.watchlist_keywords = [
            "tristeza", "vacío", "oscuridad", "miedo", "pánico", "abandono"
        ]

    def validate_text(self, text: str) -> TextValidationResult:
        """
        Analiza un texto (prompt o guion) buscando riesgos.
        """
        flagged = []
        risk_score = 0.0
        
        # Check Blacklist (Fatal fail)
        for pattern in self.blacklist_patterns:
            matches = re.findall(pattern, text)
            if matches:
                flagged.extend(matches)
                risk_score = 1.0 # Max risk
        
        # Check Watchlist (Accumulative risk)
        text_lower = text.lower()
        for word in self.watchlist_keywords:
            if word in text_lower:
                flagged.append(word)
                risk_score += 0.2
        
        # Cap risk score
        risk_score = min(risk_score, 1.0)
        
        is_safe = risk_score < 0.5 
        
        return TextValidationResult(
            is_safe=is_safe,
            flagged_phrases=list(set(flagged)),
            risk_score=risk_score,
            sanitized_text=text if is_safe else "[REDACTED/UNSAFE]"
        )

    def gate_session_parameters(self, profile: SafetyProfile) -> SessionConstraints:
        """
        Calcula los límites físicos de la sesión (Gating) basado en el perfil.
        """
        # Defaults
        constraints = SessionConstraints(
            allowed=True,
            max_depth=BrainwaveBand.THETA,
            max_duration_sec=1800, # 30 min default
            prohibited_frequencies=[]
        )
        
        # Regla 1: Psicosis/Esquizofrenia -> Bloqueo total de disociación
        if ClinicalFlag.PSYCHOSIS_HISTORY in profile.clinical_flags:
            constraints.allowed = False
            constraints.reason = "Clinical safety lock: History of psychosis precludes automated hypnosis."
            return constraints
            
        # Regla 2: Ansiedad -> Limitar profundidad rápida e intensidad
        if ClinicalFlag.ANXIETY in profile.clinical_flags:
            constraints.max_depth = BrainwaveBand.ALPHA # No pasar a Theta profundo solo
            constraints.forced_induction_style = InductionStyle.PERMISSIVE # Evitar autoritario
            constraints.max_duration_sec = 1800  # 30 min max - Elite Performance
        
        # Regla 3: Insomnio -> Permitir Delta (Sueño) y eliminar Grounding final si es Sleep Mode
        # (Aquí simplificamos, asumimos que si es insomnio, buscamos sueño)
        if ClinicalFlag.INSOMNIA in profile.clinical_flags:
            constraints.max_depth = BrainwaveBand.DELTA
        
        # Regla 4: Historial de Convulsiones -> Prohibir frecuencias parpadeantes o binaurales fuertes
        if ClinicalFlag.SEIZURE_HISTORY in profile.clinical_flags:
            constraints.prohibited_frequencies = ["Isocronic_Tones", "Strobe_Light"]
            
        return constraints
