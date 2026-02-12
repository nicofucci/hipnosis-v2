"""
LAB 04: SESSION ENGINE INTEGRATION
Prueba de integración completa:
UserProfile -> Orchestrator -> SonicEngine -> MixPlan -> AudioRenderer -> .wav
"""

import os
import sys

# Asegurar que el path raíz está en sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.contracts import UserProfile
from src.engines.session_engine import SessionEngine

def run_lab():
    print("🧪 LAB 04: SESSION ENGINE INTEGRATION")
    print("====================================")
    
    # 1. Crear Perfil Mock
    user = UserProfile(
        id="leo_test",
        name="Leo",
        clinical_flags=[], # Sin restricciones
        recents=[]
    )
    
    # 2. Inicializar Motor
    engine = SessionEngine()
    
    # 3. Definir Salida
    output_dir = "storage/sessions"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_path = os.path.join(output_dir, "lab_04_full_session.wav")
    
    # 4. Ejecutar
    try:
        print(f"🚀 Generando sesión para {user.name}...")
        final_path = engine.create_session(
            user=user, 
            goal="relaxation", 
            output_path=output_path
        )
        print(f"✅ EXITO: Audio guardado en {final_path}")
        
    except Exception as e:
        print(f"❌ FALLO: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_lab()
