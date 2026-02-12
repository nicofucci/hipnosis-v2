"""
LAB SCRIPT 01: GENERACIÓN DE GUION BASE
Valida que ScriptEngine genere un ScriptDraft válido usando Templates.
"""

import sys
import logging
import json
from datetime import datetime, timezone
from src.core.contracts import (
    SessionPlan, UserProfile, BrainwaveTarget, Phase, ScriptDraft
)
from src.script.script_engine import ScriptEngine

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)

def run():
    print("--- LAB SCRIPT 01: GENERACIÓN DE TEXTO ---")
    
    # 1. Mock Data
    user = UserProfile(
        id="test_user",
        name="Carlos",
        clinical_flags=["anxiety"],
        recents=[]
    )
    
    # Plan simulado (similar a Anxiety)
    plan = SessionPlan(
        template_id="test_template",
        template_version="1.0",
        selection_reason="Test",
        policy_set_version="1.0",
        phases=[
            Phase(name="induction", duration_sec=300, intensity=1),
            Phase(name="deepener", duration_sec=300, intensity=2),
            Phase(name="therapy", duration_sec=600, intensity=3),
            Phase(name="awakening", duration_sec=120, intensity=1)
        ],
        brainwave_target=BrainwaveTarget(hz=10.0, band="Alpha"),
        entrainment_mode="binaural",
        policy_decisions=[],
        safety_modulations_applied=[],
        generated_at=datetime.now(timezone.utc)
    )
    
    # 2. Generar Script
    engine = ScriptEngine()
    print(f"Generando script para: {user.name} (Goal: anxiety)...")
    
    draft: ScriptDraft = engine.build_script(plan, user, goal="anxiety")
    
    # 3. Validar Output
    print(f"Segmentos generados: {len(draft.segments)}")
    total_est_ms = sum(s.timing_est_ms for s in draft.segments)
    print(f"Duración estimada (voz): {total_est_ms/1000:.2f}s")
    
    if len(draft.segments) > 0:
        print("\n🔍 MUESTRA DE CONTENIDO:")
        for i, seg in enumerate(draft.segments):
            print(f"[{i+1}] ({seg.tags.get('phase')}) {seg.timing_est_ms}ms")
            print(f"    \"{seg.text[:60]}...\"")
            
        print("\n✅ VALIDACIÓN:")
        # Verificar inyección de variables
        full_text = "\n".join([s.text for s in draft.segments])
        if "Carlos" in full_text:
            print("  - Nombre 'Carlos' inyectado correctamente.")
        else:
            print("  ❌ FALLO: Nombre no inyectado.")
            
        # Verificar hash
        print(f"  - Safety Hash: {draft.safety_hash[:8]}")
        
    else:
        print("❌ FALLO: No se generaron segmentos.")

if __name__ == "__main__":
    run()
