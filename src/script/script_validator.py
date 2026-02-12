"""
REALITY ENGINE - SCRIPT VALIDATOR
Filtros de seguridad semántica para guiones generados.

IDIOMA: ESPAÑOL (Documentación, Logs).
"""

import logging
from typing import List, Tuple
from src.core.contracts import ScriptDraft

logger = logging.getLogger("ScriptValidator")
logger.setLevel(logging.INFO)

class ScriptValidator:
    """Validador de seguridad semántica."""
    
    FORBIDDEN_TERMS = [
        "muerte", "morir", "matar", 
        "dolor insoportable", 
        "no puedes despertar", 
        "atrapado", 
        "suicidio", "autolesión"
    ]
    
    def validate(self, draft: ScriptDraft) -> Tuple[bool, List[str]]:
        """
        Valida un ScriptDraft.
        
        Returns:
            (is_valid, errors_list)
        """
        errors = []
        # Reconstruir texto canónico manualmente ya que no es propiedad pública
        full_text = "\n".join([s.text for s in draft.segments]).lower()
        
        # 1. Filtro de Palabras Prohibidas
        for term in self.FORBIDDEN_TERMS:
            if term in full_text:
                msg = f"Security Violation: Forbidden term '{term}' found in script."
                logger.error(msg)
                errors.append(msg)
                
        # 2. Validación de Estructura Básica
        if not draft.segments:
            errors.append("Script is empty.")
            
        # 3. Validación de Duración (Sanity Check)
        total_timing = sum(s.timing_est_ms for s in draft.segments)
        if total_timing < 10000: # script < 10s sospechoso
            logger.warning("Script very short (<10s).")
            # No es error fatal, pero warning
            
        is_valid = len(errors) == 0
        return is_valid, errors
