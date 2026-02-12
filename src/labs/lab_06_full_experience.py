"""
LAB 06: FULL EXPERIENCE (MVP)
Flujo completo:
1. Onboarding (Entrevista CLI)
2. Perfilado
3. Generación de Sesión (SessionEngine + Chatterbox)
4. Resultado Final
"""

import os
import sys

# Asegurar path root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.onboarding import OnboardingManager
from src.engines.session_engine import SessionEngine

def run_lab():
    # 1. Onboarding
    onboarding = OnboardingManager()
    user_profile, user_goal, script_context = onboarding.run_cli_interview()
    
    print(f"\n👤 Perfil: {user_profile.name} | Mood: {script_context.current_mood} | Lugar: {script_context.preferred_place}")
    print("------------------------------------------------")
    
    # 2. Inicializar Motor
    engine = SessionEngine()
    
    # 3. Definir Salida
    output_dir = "storage/sessions"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filename = f"sesion_{user_profile.name}_{user_goal}.wav".replace(" ", "_").lower()
    output_path = os.path.join(output_dir, filename)
    
    # 4. Generar
    try:
        print(f"🚀 Iniciando generación de realidad...")
        final_path = engine.create_session(
            user=user_profile, 
            goal=user_goal, 
            output_path=output_path,
            context=script_context
        )
        print(f"\n✅ SESIÓN COMPLETADA")
        print(f"📂 Archivo: {final_path}")
        print("🎧 Escúchalo ahora para iniciar tu transformación.")
        
    except Exception as e:
        print(f"❌ ERROR CRÍTICO: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_lab()
