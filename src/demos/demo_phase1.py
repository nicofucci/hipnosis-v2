"""
REALITY ENGINE - PHASE 1 FINAL DEMO
Genera 3 casos de prueba para validar determinismo, safety gating y estructura de sesiones.
Output: JSON files en /outputs/phase1/
Idioma: Español
"""

import os
import json
import logging
from src.core.contracts import UserProfile
from src.core.orchestrator import OrchestratorV1

# Configurar logs
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def run_demo():
    print("--- INICIANDO DEMO PHASE 1 (FINAL) ---")
    
    # 1. Preparar Directorio
    output_dir = os.path.join("outputs", "phase1")
    os.makedirs(output_dir, exist_ok=True)
    
    orchestrator = OrchestratorV1()
    
    # 2. Definir Perfiles de Prueba
    profiles = [
        {
            "alias": "A_Anxiety",
            "flags": ["anxiety"],
            "goal": "sleep", # Intenta ir profundo, debe ser limitado a Alpha
            "duration": 2400 # 40 min, debe ser limitado a 20 min
        },
        {
            "alias": "B_Insomnia",
            "flags": ["insomnia"],
            "goal": "sleep", # Delta permitido
            "duration": 1800 # 30 min normo
        },
        {
            "alias": "C_Seizure",
            "flags": ["seizure_history"],
            "goal": "stress", # Theta normal
            "duration": 1800 # 30 min, pero debe desactivar binaural
        }
    ]
    
    results = []

    for p in profiles:
        print(f"\n🧪 Procesando Caso: {p['alias']}")
        
        user = UserProfile(
            id=f"user_{p['alias']}",
            name=f"Test {p['alias']}",
            clinical_flags=p['flags'],
            recents=[]
        )
        
        try:
            plan = orchestrator.build_session_plan(
                user_profile=user,
                requested_duration_sec=p['duration'],
                requested_goal=p['goal']
            )
            
            # Imprimir Resumen Solicitado
            print(f"   > Session ID:      {plan.session_id}")
            print(f"   > Plan Hash:       {plan.plan_hash}")
            print(f"   > Template:        {plan.template_id}")
            print(f"   > Entrainment:     {plan.entrainment_mode}")
            print(f"   > Target Band:     {plan.brainwave_target.band}")
            
            # Guardar JSON
            filename = f"plan_{p['alias']}.json"
            filepath = os.path.join(output_dir, filename)
            
            # Serializar (hacemos dump manual para mostrar timestamps si queremos, 
            # pero el hash ya está computado)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(plan.model_dump_json(indent=2))
                
            print(f"   ✅ Guardado en: {filepath}")
            results.append(True)
            
        except Exception as e:
            print(f"   ❌ FALLO: {e}")
            results.append(False)
            import traceback
            traceback.print_exc()

    if all(results):
        print("\n✨ DEMO COMPLETADA EXITOSAMENTE. TODOS LOS PLANES GENERADOS.")
    else:
        print("\n⚠️ DEMO COMPLETADA CON ERRORES.")

if __name__ == "__main__":
    run_demo()
