"""
REALITY ENGINE - SCRIPT TEMPLATES
Base de datos de textos hipnóticos pre-validados.
Estructurados por fase e intensidad.

IDIOMA: ESPAÑOL (Contenido Terapéutico).
"""

from typing import Dict, List

class ScriptLibrary:
    """Biblioteca de templates de guion."""
    
    INDUCTIONS: Dict[str, List[str]] = {
        "progressive_relaxation": [
            "Cierra los ojos y toma una respiración profunda...",
            "Siente cómo el aire llena tus pulmones, llevándote paz y calma.",
            "Al exhalar, deja ir cualquier tensión del día.",
            "Visualiza una luz cálida recorriendo tu cuerpo, desde la cabeza hasta los pies.",
            "Tus párpados se sienten pesados, muy pesados, cómodamente pesados."
        ],
        "fixation": [
            "Centra tu atención en un punto imaginario frente a ti.",
            "Mantén tu enfoque allí, mientras tu respiración se vuelve rítmica y pausada.",
            "A medida que te concentras, el resto del mundo se desvanece.",
            "Permite que tus ojos se cierren cuando estén listos para descansar."
        ]
    }
    
    DEEPENERS: Dict[str, List[str]] = {
        "countdown_10_1": [
            "Ahora contaré del 10 al 1, y con cada número, te relajarás más profundamente.",
            "10... descendiendo hacia la calma.",
            "9... más y más relajado.",
            "8... soltando todo control.",
            "7... 6... entrando en un espacio de paz absoluta.",
            "5... a mitad de camino, sintiéndote seguro.",
            "4... 3... mente tranquila, cuerpo dormido.",
            "2... casi en lo profundo.",
            "1... Relajación total."
        ],
        "staircase": [
            "Imagina una escalera hermosa frente a ti.",
            "Comienzas a bajar, escalón por escalón.",
            "Con cada paso, te sientes el doble de relajado que antes.",
            "Bajando... más profundo... más profundo."
        ]
    }
    
    THERAPY: Dict[str, List[str]] = {
        "anxiety_release": [
            "En este estado de calma, {name}, estás seguro y protegido.",
            "Imagina que tu ansiedad es como una nube gris que se aleja con el viento.",
            "Eres capaz de manejar cualquier situación con tranquilidad y confianza.",
            "Cada día te sientes más sereno y en control de tus emociones.",
            "Tu objetivo de {goal} es una realidad que construyes con cada respiración."
        ],
        "sleep_induction": [
            "Todo tu cuerpo está listo para descansar profundamente.",
            "Tu mente se desconecta, flotando en un mar de tranquilidad.",
            "Nada importa ahora, solo el descanso reparador.",
            "Permítete dormir, {name}, te lo mereces."
        ],
        "general_wellbeing": [
            "Siente cómo cada célula de tu cuerpo vibra con salud y energía positiva.",
            "Te aceptas y te valoras tal como eres.",
            "Estás en paz contigo mismo y con el mundo que te rodea."
        ]
    }
    
    AWAKENING: Dict[str, List[str]] = {
        "standard_wake": [
            "Poco a poco, ve regresando a tu conciencia normal.",
            "Voy a contar del 1 al 5.",
            "1... Siente la energía volviendo a tus manos y pies.",
            "2... Respira profundamente, llenándote de oxígeno.",
            "3... Tu mente se despeja, te sientes renovado.",
            "4... Mueve suavemente tu cuerpo.",
            "5... Abre los ojos, sintiéndote despierto, alerta y muy bien."
        ],
        "sleep_handoff": [
            "Ahora, simplemente déjate llevar hacia un sueño profundo y natural.",
            "Descansa toda la noche y despierta mañana lleno de energía.",
            "Buenas noches."
        ]
    }

    @classmethod
    def get_template(cls, category: str, key: str) -> List[str]:
        """Recupera un template por categoría y llave. Retorna fallback si no existe."""
        if category == "induction":
            return cls.INDUCTIONS.get(key, cls.INDUCTIONS["progressive_relaxation"])
        elif category == "deepener":
            return cls.DEEPENERS.get(key, cls.DEEPENERS["countdown_10_1"])
        elif category == "therapy":
            return cls.THERAPY.get(key, cls.THERAPY["general_wellbeing"])
        elif category == "awakening":
            return cls.AWAKENING.get(key, cls.AWAKENING["standard_wake"])
        return ["(Silencio Terapéutico)"]
