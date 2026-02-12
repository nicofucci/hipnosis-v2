"""
REALITY ENGINE - ONBOARDING MANAGER
Gestor de la experiencia inicial y captura de perfil.
Convierte respuestas del usuario en un UserProfile estructurado.
"""

import logging
from typing import List, Optional
import uuid

from src.core.contracts import UserProfile

logger = logging.getLogger("Onboarding")

class OnboardingManager:
    """
    Gestiona el cuestionario inicial y la creación de perfiles.
    Por ahora es CLI, luego puede conectarse a una UI web.
    """
    
    def run_cli_interview(self) -> UserProfile:
        """Ejecuta una entrevista interactiva en terminal."""
        print("\n🔮 REALITY ENGINE - INICIO DE SESIÓN")
        print("===================================")
        
        # 1. Nombre
        name = self._ask("¿Cómo te gusta que te llamen?", default="Viajero")
        
        # 2. Objetivo
        print("\n¿Qué buscas en esta sesión?")
        print("1. Relajación Profunda")
        print("2. Dormir Mejor")
        print("3. Energía y Foco")
        print("4. Liberar Ansiedad")
        
        goal_map = {
            "1": "relaxation",
            "2": "sleep",
            "3": "focus",
            "4": "anxiety_release"
        }
        goal_sel = self._ask("Elige una opción (1-4)", default="1")
        selected_goal = goal_map.get(goal_sel, "relaxation")
        
        # 3. Estado Actual (Contexto Efímero)
        print("\n¿Cómo te sientes ahora mismo?")
        print("1. Normal / Bien")
        print("2. Ansioso / Estresado")
        print("3. Cansado / Agotado")
        print("4. Excitado / Hiperactivo")
        
        mood_map = {
            "1": "normal",
            "2": "anxious",
            "3": "tired",
            "4": "excited"
        }
        mood_sel = self._ask("Elige (1-4)", default="1")
        current_mood = mood_map.get(mood_sel, "normal")
        
        # 4. Lugar Seguro
        preferred_place = self._ask("\nImagina un lugar donde te sientes totalmente a salvo y en paz (ej. 'una playa desierta', 'una cabaña en el bosque'). ¿Cuál es?", default="un jardín tranquilo")

        # 5. Construcción del Perfil
        # En el futuro, esto analizaría texto para sacar 'clinical_flags'.
        # Por ahora simple.
        
        print("\n✨ Analizando perfil biométrico y emocional...")
        
        user_id = str(uuid.uuid4())[:8]
        
        profile = UserProfile(
            id=user_id,
            name=name,
            clinical_flags=[], # Lógica futura de safety
            recents=[selected_goal]
        )
        
        # Importamos aquí o arriba (mejor arriba pero esto es parche rápido compatible con tool limits)
        from src.core.contracts import ScriptContext
        context = ScriptContext(current_mood=current_mood, preferred_place=preferred_place)
        
        return profile, selected_goal, context

    def _ask(self, question: str, default: Optional[str] = None) -> str:
        prompt = f"{question} "
        if default:
            prompt += f"[{default}]: "
        else:
            prompt += ": "
            
        response = input(prompt).strip()
        if not response and default:
            return default
        return response
