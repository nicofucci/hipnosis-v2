import random
from typing import Dict, List, Optional
from src.core.contracts import UserProfile, SessionPlan, ScriptContext

class ScriptTemplates:
    """
    Biblioteca de plantillas de texto hipnótico en español.
    """
    
    # --- INDUCCIONES (Por Estado de Ánimo) ---
    INDUCTIONS = {
        "normal": [
            (
                "Hola {name}. Siéntate o recuéstate cómodamente. Cierra los ojos. "
                "Quiero que tomes una respiración profunda... mantén el aire... y suéltalo lentamente. "
                "Con cada respiración, tu cuerpo se siente más y más pesado, más y más relajado. "
                "Deja que los sonidos a tu alrededor se desvanezcan, y concéntrate solo en mi voz. "
            ),
            (
                "Bienvenido, {name}. Encuentra una postura cómoda y cierra tus ojos ahora. "
                "Imagina una luz cálida que baja desde tu cabeza, relajando cada músculo que toca. "
                "Frente, ojos, mandíbula... cuello, hombros... todo se suelta. "
                "No hay nada que hacer, ningún lugar a donde ir. Solo estar aquí, ahora. "
            )
        ],
        "anxious": [
            (
                "Hola {name}. Sé que tu mente puede estar corriendo rápido, pero estás a salvo aquí. Cierra los ojos. "
                "Vamos a calmarnos juntos con tu respiración. Inhala despacio... 1, 2, 3, 4... Retén... y exhala largo... 1, 2, 3, 4, 5, 6. "
                "Eso es. Otra vez. Inhala calma... exhala tensión. Tu sistema nervioso comienza a entender que está seguro. "
                "Siente el soporte bajo tu cuerpo. La ansiedad es solo energía, y ahora la dejamos ir con cada exhalación. "
            )
        ],
        "tired": [
            (
                "Hola {name}. Sé que ha sido largo, pero ya puedes soltar todo el esfuerzo. Cierra los ojos. "
                "No necesitas hacer nada más. Ríndete a la gravedad. Deja que tu cuerpo se hunda en la superficie que te sostiene. "
                "Tus párpados son pesados, placenteramente pesados. Es un alivio dejar de sostenerse. "
                "Permítete descansar. Permítete detenerte completamente. Ahora. "
            )
        ],
        "excited": [
            (
                "Hola {name}. Esa energía que sientes es bienvenida. Cierra los ojos y vamos a canalizarla. "
                "Siente esa vibración en tu cuerpo. No trates de detenerla, solo obsérvala. "
                "Imagina que esa electricidad se suaviza, convirtiéndose en una corriente fluida y serena, como un río tranquilo. "
                "Toda esa potencia ahora se enfoca hacia adentro, llevándote a un estado de profunda concentración interior. "
            )
        ]
    }

    DEEPENERS = [
        (
            "Ahora voy a contar del diez al uno. Con cada número, te hundirás más profundo en este estado de paz. "
            "Diez... descendiendo. Nueve... más y más profundo hacia tu lugar especial. "
            "Ocho... tu mente se calma. Siete... imagina que viajas hacia {preferred_place}. "
            "Seis... Cinco... ya casi puedes verlo. Cuatro... Tres... casi ahí. "
            "Dos... Uno... Estás en tu {preferred_place}. Míralo, siéntelo. Es tu santuario personal. "
            "Aquí estás totalmente a salvo y protegido. "
        )
    ]

    TRANSFORMATION_SCRIPTS = {
        "v1": (
            "[INDUCCIÓN]\n"
            "Hola {name}. Hoy no solo vamos a relajarnos. Hoy vamos a cambiar tu realidad. "
            "Cierra los ojos y respira... siente cómo el aire entra y sale... 4... 7... 8... "
            "Permite que mi voz te guíe a ese estado profundo donde todo es moldeable. "
            "Imagina que estás en tu {preferred_place}. Siente la seguridad de este santuario. "
            "Aquí, tu mente subconsciente está abierta y lista para ejecutar nuevas instrucciones.\n\n"
            
            "[LA PURGA]\n"
            "Ahora, quiero que visualices eso que te pesa... eso que llamamos '{pain_point}'. "
            "Míralo frente a ti como una forma oscura, densa. Mira cómo te ha limitado. "
            "Pero observa... ahora lo sacas de tu cuerpo. Lo pones frente a ti. "
            "Ves cómo se aleja... se hace pequeño... pierde color... se vuelve blanco y negro... "
            "Se aleja tanto que es solo un punto en el horizonte... y desaparece. "
            "Siente la ligereza. Ese peso ya no es tuyo. Se ha ido.\n\n"
            
            "[EL MILAGRO]\n"
            "En este espacio vacío y limpio, invoca tu deseo. Has pedido: '{miracle_desire}'. "
            "No lo imagines en el futuro. Vívelo AHORA. Siente que YA es tu realidad. "
            "¿Cómo respiras teniendo eso? ¿Cómo caminas? ¿Qué ves a tu alrededor? "
            "La certeza inunda cada célula de tu cuerpo. Es tuyo. El universo ya ha dicho que SÍ. "
            "Siente la gratitud de que esto ya es un hecho consumado.\n\n"
            
            "[ANCLAJE DE GRATITUD]\n"
            "Y para sellar este cambio, conecta con el amor. Piensa en {anchor_1}... siente ese amor. "
            "Piensa en {anchor_2}... deja que esa gratitud expanda tu pecho. "
            "Piensa en {anchor_3}... Siente cómo vibras en una frecuencia superior. "
            "Esta vibración es la que materializa tu deseo. Guárdala en tu corazón.\n\n"
            
            "[DESPERTAR]\n"
            "Ahora, lentamente, vuelve a este momento, trayendo contigo esta nueva realidad. "
            "1... Siente tu cuerpo. 2... Respira energía. 3... Mueve los dedos. "
            "4... Sintiéndote renovado y poderoso. 5... Abre los ojos. Bienvenido a tu nueva vida."
        )
    }

    WORK_SCRIPTS = {
        "rest_recovery": (
            "En este estado de profunda calma, en tu {preferred_place}, tu cuerpo activa sus mecanismos naturales de curación. "
            "Cada célula se regenera. La fatiga se disuelve como niebla bajo el sol. "
            "Siente cómo este entorno te nutre, sanando cualquier tensión, cualquier estrés acumulado. "
            "Todo está bien. Estás a salvo y en paz. "
        ),
        "focus": (
            "Tu mente se vuelve clara y afilada como un láser. Las distracciones resbalan sin afectarte. "
            "Siente cómo tu capacidad de concentración aumenta. Eres capaz de dirigir tu atención a voluntad, "
            "manteniendo el foco sin esfuerzo. Nada te perturba. Tienes el control total de tu atención. "
        ),
        "sleep": (
            "Deja que la oscuridad suave y reconfortante te envuelva como una manta tibia en este {preferred_place}. "
            "Tus pensamientos se vuelven lentos, difusos. El peso de tu cuerpo es agradable. "
            "Ya no es necesario estar despierto. Es seguro dormir. Es seguro descansar profundamente. "
            "Déjate llevar hacia el mundo de los sueños desde tu refugio seguro. "
        ),
        "creative": (
            "Tu mente se abre a nuevas posibilidades. Las barreras de la lógica se suavizan, "
            "permitiendo que fluyan las ideas, las imágenes y las conexiones inesperadas. "
            "Eres una fuente inagotable de creatividad. Confía en tu intuición. Confía en lo que surge "
            "desde lo profundo de tu subconsciente. "
        ),
        "energy": (
            "Siente una chispa de energía vital encendiéndose en tu centro. "
            "Esta luz crece, llenándote de fuerza, motivación y poder. "
            "Te sientes capaz, despierto y listo para la acción. "
            "Una vitalidad ilimitada recorre tus venas ahora mismo. "
        ),
        "anxiety_release": (
            "Observa esa sensación de ansiedad como si fuera una nube lejana en el cielo de tu {preferred_place}. "
            "No eres la nube, eres el cielo. Inmenso, despejado y eterno. "
            "La nube pasa, se disuelve y desaparece. Tú permaneces. "
            "Siente la libertad de soltar el miedo. Eres fuerte, eres capaz y estás en control. "
        )
    }

    AWAKENINGS = {
        "default": (
            "Poco a poco, vas a regresar a tu estado de vigilia, trayendo contigo esta sensación de bienestar desde tu {preferred_place}. "
            "Contaré del uno al cinco. Uno... regresando. Dos... sintiendo tu cuerpo. Tres... respira profundo. "
            "Cuatro... moviendo dedos de manos y pies. Cinco... ojos abiertos, despierto y renovado. "
        ),
        "sleep": (
            "Y ahora, simplemente continúa derivando, más y más profundo, hacia un sueño reparador en tu {preferred_place}. "
            "Descansa. Duerme. Buenas noches. "
        )
    }

    @staticmethod
    def get_work_script(goal_key: str) -> str:
        # Mapeo de objetivos
        mapping = {
            "dormir": "sleep", "sueño": "sleep", "sleep": "sleep",
            "descanso": "rest_recovery", "relax": "rest_recovery", "relajación": "rest_recovery",
            "concentracion": "focus", "foco": "focus",
            "creatividad": "creative",
            "energia": "energy",
            "ansiedad": "anxiety_release", "anxiety_release": "anxiety_release"
        }
        
        # Normalizar input
        key = mapping.get(goal_key.lower(), "rest_recovery") 
        return ScriptTemplates.WORK_SCRIPTS.get(key, ScriptTemplates.WORK_SCRIPTS["rest_recovery"])


class ScriptEngine:
    def __init__(self):
        pass

    def build_script(self, user_profile: UserProfile, session_plan: SessionPlan, goal: str, context: Optional[ScriptContext] = None) -> str:
        """
        Construye un guión completo concatenando las partes, adaptado al contexto.
        """
        
        # LOGICA DE TRANSFORMACIÓN (Protocolo de Transformación Profunda v1)
        if context and context.miracle_desire:
            # Si hay un milagro definido, usamos el script de transformación directamente
            body = ScriptTemplates.TRANSFORMATION_SCRIPTS["v1"]
            
            # Formateamos con variables extendidas
            full_script = body.format(
                name=user_profile.name,
                preferred_place=context.preferred_place if context and context.preferred_place else "lugar especial",
                pain_point=context.pain_point if context and context.pain_point else "ese bloqueo",
                miracle_desire=context.miracle_desire,
                anchor_1=context.gratitude_anchors[0] if context and context.gratitude_anchors and len(context.gratitude_anchors)>0 else "alguien a quien amas",
                anchor_2=context.gratitude_anchors[1] if context and context.gratitude_anchors and len(context.gratitude_anchors)>1 else "un momento feliz",
                anchor_3=context.gratitude_anchors[2] if context and context.gratitude_anchors and len(context.gratitude_anchors)>2 else "tu propia vida"
            )
            
            # v3.2 HYPNOTIC PACING (Applied to Transformation Script)
            full_script = full_script.replace(".", "... ...")
            full_script = full_script.replace(",", "...")
            full_script = full_script.replace("\n", "\n\n")
            
            return full_script

        # --- LOGICA STANDARD (Goal based) ---
        
        # Context default si es None
        current_mood = context.current_mood if context else "normal"
        preferred_place = context.preferred_place if context else "lugar especial"
        
        # 1. Inducción (Basada en Mood)
        # Seleccionamos lista basada en mood, fallback a normal si no existe
        induction_list = ScriptTemplates.INDUCTIONS.get(current_mood, ScriptTemplates.INDUCTIONS["normal"])
        induction = random.choice(induction_list)
        
        # 2. Profundización
        deepener = random.choice(ScriptTemplates.DEEPENERS)
        
        # 3. Trabajo (Work)
        work = ScriptTemplates.get_work_script(goal)
        
        # 4. Salida (Awakening)
        is_sleep_goal = goal.lower() in ["dormir", "sueño", "sleep"]
        awakening = ScriptTemplates.AWAKENINGS["sleep"] if is_sleep_goal else ScriptTemplates.AWAKENINGS["default"]
        
        # Ensamblar
        full_script = f"{induction}\n\n{deepener}\n\n{work}\n\n{awakening}"
        
        # Reemplazo de variables (incluyendo las nuevas context vars)
        full_script = full_script.format(
            name=user_profile.name,
            preferred_place=preferred_place
        )
        
        # v3.2 HYPNOTIC PACING
        # Inyectar pausas forzadas para ElevenLabs
        # 1. Doble salto de linea -> Pausa larga
        # 2. Puntos -> '... ...'
        full_script = full_script.replace(".", "... ...")
        full_script = full_script.replace(",", "...")
        full_script = full_script.replace("\n", "\n\n")
        
        return full_script
