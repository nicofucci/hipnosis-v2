"""
DECONSTRUCTOR — Frequency Advisor
Analyzes session descriptions and recommends optimal binaural/solfeggio frequencies.
Uses keyword matching and therapeutic knowledge base.
"""

import re
import logging
from typing import Dict, List, Any

logger = logging.getLogger("Deconstructor.Advisor")

# ─── THERAPEUTIC KNOWLEDGE BASE ──────────────────────────────
# Maps session themes to optimal frequency configurations.
# Each entry: binaural preset, solfeggio frequencies, rationale.

THERAPY_PROFILES = {
    "sleep": {
        "keywords": ["dormir", "sueño", "insomnio", "sleep", "insomnia", "descanso", "nocturno"],
        "preset": "deep_sleep",
        "solfeggio": [174, 285, 396],
        "rationale": "Delta 2Hz para sueño profundo. 174Hz alivia dolor y tensión, 285Hz regenera tejidos, 396Hz libera miedos nocturnos.",
        "carrier_hz": 150,
    },
    "healing": {
        "keywords": ["sanar", "curar", "dolor", "heal", "pain", "enfermedad", "recuperación", "salud", "sanación"],
        "preset": "healing",
        "solfeggio": [174, 285, 528],
        "rationale": "Delta 3.5Hz para regeneración celular. 174Hz base de sanación, 285Hz reparación de tejidos, 528Hz reparación de ADN.",
        "carrier_hz": 174,
    },
    "trauma": {
        "keywords": ["trauma", "ptsd", "abuso", "miedo", "fobia", "ansiedad", "pánico", "angustia", "temor"],
        "preset": "hypnosis",
        "solfeggio": [396, 417, 528],
        "rationale": "Theta 5Hz para acceso subconsciente profundo. 396Hz libera miedo/culpa, 417Hz facilita el cambio, 528Hz transforma.",
        "carrier_hz": 200,
    },
    "hypnosis_deep": {
        "keywords": ["hipnosis", "trance", "subconsciente", "hipnótico", "sugestión", "reprogramar", "programación"],
        "preset": "hypnosis",
        "solfeggio": [396, 528, 852],
        "rationale": "Theta 5Hz — frecuencia óptima para trance hipnótico. 396Hz abre el subconsciente, 528Hz amplifica la transformación, 852Hz conecta con el orden espiritual.",
        "carrier_hz": 200,
    },
    "meditation": {
        "keywords": ["meditación", "meditar", "mindfulness", "zen", "consciencia", "presente", "atención plena"],
        "preset": "meditation",
        "solfeggio": [528, 639, 852],
        "rationale": "Theta 6Hz para meditación profunda. 528Hz vibración del amor, 639Hz armonía relacional, 852Hz despertar espiritual.",
        "carrier_hz": 200,
    },
    "anxiety": {
        "keywords": ["ansiedad", "estrés", "nervios", "calma", "relajar", "anxiety", "stress", "relax", "tensión"],
        "preset": "relaxation",
        "solfeggio": [396, 528, 639],
        "rationale": "Alpha 10Hz para relajación consciente. 396Hz libera tensión emocional, 528Hz equilibra, 639Hz restaura armonía.",
        "carrier_hz": 250,
    },
    "confidence": {
        "keywords": ["confianza", "autoestima", "seguridad", "confidence", "self-esteem", "valor", "empoderamiento"],
        "preset": "calm_focus",
        "solfeggio": [417, 528, 741],
        "rationale": "Alpha 12Hz para foco calmo y seguridad. 417Hz facilita cambio positivo, 528Hz transforma, 741Hz despierta intuición.",
        "carrier_hz": 300,
    },
    "creativity": {
        "keywords": ["creatividad", "creative", "inspiración", "arte", "música", "escribir", "imaginación"],
        "preset": "creativity",
        "solfeggio": [528, 741, 852],
        "rationale": "Theta 7.5Hz para flujo creativo. 528Hz vibración creadora, 741Hz intuición artística, 852Hz visión expandida.",
        "carrier_hz": 220,
    },
    "focus": {
        "keywords": ["concentración", "foco", "estudio", "trabajo", "productividad", "focus", "atención", "rendimiento"],
        "preset": "focus",
        "solfeggio": [741, 852],
        "rationale": "Beta 18Hz para concentración intensa. 741Hz claridad mental, 852Hz orden cognitivo.",
        "carrier_hz": 300,
    },
    "learning": {
        "keywords": ["aprender", "aprendizaje", "memoria", "idioma", "lenguaje", "learning", "memory", "estudio",
                     "super learning", "lectura", "comprensión", "retención", "inteligencia", "cerebro"],
        "preset": "super_learning",
        "solfeggio": [528, 741, 963],
        "rationale": "Gamma 40Hz para super aprendizaje y neuroplasticidad. 528Hz potencia la absorción, 741Hz activa intuición lingüística, 963Hz conecta con la conciencia superior.",
        "carrier_hz": 400,
    },
    "abundance": {
        "keywords": ["abundancia", "dinero", "prosperidad", "riqueza", "éxito", "abundance", "wealth", "money", "manifestar"],
        "preset": "calm_focus",
        "solfeggio": [417, 528, 888],
        "rationale": "Alpha 12Hz para mentalidad de abundancia. 417Hz rompe bloqueos, 528Hz vibración de transformación, 888Hz frecuencia de abundancia infinita.",
        "carrier_hz": 300,
    },
    "spiritual": {
        "keywords": ["espiritual", "chakra", "pineal", "despertar", "kundalini", "tercer ojo", "ascensión",
                     "spiritual", "enlightenment", "iluminación", "cósmico", "divino"],
        "preset": "peak_awareness",
        "solfeggio": [852, 963],
        "rationale": "Gamma 50Hz para conciencia expandida. 852Hz activa el tercer ojo, 963Hz corona/conexión divina.",
        "carrier_hz": 432,
    },
    "sexual": {
        "keywords": ["sexual", "libido", "intimidad", "placer", "sensualidad", "orgasmo", "tantra", "bienestar sexual"],
        "preset": "relaxation",
        "solfeggio": [285, 396, 639],
        "rationale": "Alpha 10Hz para conexión corporal profunda. 285Hz activa el chakra sacro, 396Hz libera bloqueos sexuales, 639Hz armoniza la conexión íntima.",
        "carrier_hz": 250,
    },
    "weight": {
        "keywords": ["peso", "adelgazar", "dieta", "comer", "obesity", "weight", "delgado", "metabolismo", "cuerpo"],
        "preset": "calm_focus",
        "solfeggio": [417, 528, 741],
        "rationale": "Alpha 12Hz para reprogramación de hábitos. 417Hz facilita el cambio conductual, 528Hz transforma la relación con el cuerpo, 741Hz activa la disciplina interior.",
        "carrier_hz": 300,
    },
    "addiction": {
        "keywords": ["adicción", "vicio", "droga", "alcohol", "fumar", "tabaco", "dejar", "abstinencia", "addiction"],
        "preset": "hypnosis",
        "solfeggio": [396, 417, 528],
        "rationale": "Theta 5Hz para acceso a patrones subconscientes. 396Hz libera la culpa, 417Hz rompe patrones destructivos, 528Hz transforma la identidad.",
        "carrier_hz": 200,
    },
}

# Default fallback
DEFAULT_PROFILE = {
    "preset": "hypnosis",
    "solfeggio": [528],
    "rationale": "Theta 5Hz es la frecuencia universal de hipnosis + 528Hz (vibración del amor y la transformación).",
    "carrier_hz": 200,
}


def analyze_session_description(description: str) -> Dict[str, Any]:
    """
    Analyze a session description and recommend optimal frequencies.
    Returns a recommendation dict with preset, solfeggio, rationale, and confidence.
    """
    if not description or len(description.strip()) < 3:
        return {
            "preset": DEFAULT_PROFILE["preset"],
            "solfeggio": DEFAULT_PROFILE["solfeggio"],
            "carrier_hz": DEFAULT_PROFILE["carrier_hz"],
            "rationale": "Descripción vacía — usando configuración universal de hipnosis.",
            "confidence": 0.3,
            "detected_themes": [],
        }

    text = description.lower().strip()
    scores = {}

    # Score each profile by keyword matches
    for profile_name, profile in THERAPY_PROFILES.items():
        score = 0
        matched_words = []
        for kw in profile["keywords"]:
            # Use word boundary matching for better accuracy
            pattern = re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
            matches = pattern.findall(text)
            if matches:
                score += len(matches)
                matched_words.append(kw)
        if score > 0:
            scores[profile_name] = {"score": score, "matched": matched_words}

    if not scores:
        return {
            "preset": DEFAULT_PROFILE["preset"],
            "solfeggio": DEFAULT_PROFILE["solfeggio"],
            "carrier_hz": DEFAULT_PROFILE["carrier_hz"],
            "rationale": "No se detectaron temas específicos. Usando Theta 5Hz + 528Hz como configuración universal.",
            "confidence": 0.4,
            "detected_themes": [],
        }

    # Sort by score (highest first)
    ranked = sorted(scores.items(), key=lambda x: x[1]["score"], reverse=True)
    best_name = ranked[0][0]
    best = THERAPY_PROFILES[best_name]

    # If multiple high-scoring themes, merge solfeggio frequencies
    merged_solfeggio = set(best["solfeggio"])
    detected_themes = [best_name]

    for name, data in ranked[1:3]:  # Top 3 themes max
        if data["score"] >= ranked[0][1]["score"] * 0.5:  # At least 50% of top score
            profile = THERAPY_PROFILES[name]
            merged_solfeggio.update(profile["solfeggio"])
            detected_themes.append(name)

    # Confidence based on match strength
    total_words = len(text.split())
    match_density = ranked[0][1]["score"] / max(total_words, 1)
    confidence = min(0.95, 0.5 + match_density * 10)

    # Build rationale
    rationale = best["rationale"]
    if len(detected_themes) > 1:
        rationale += f"\n\nTemas detectados: {', '.join(detected_themes)}. Frecuencias combinadas para máximo efecto."

    result = {
        "preset": best["preset"],
        "solfeggio": sorted(list(merged_solfeggio)),
        "carrier_hz": best.get("carrier_hz", 200),
        "rationale": rationale,
        "confidence": round(confidence, 2),
        "detected_themes": detected_themes,
    }

    logger.info(f"Advisor: themes={detected_themes}, preset={best['preset']}, confidence={confidence:.2f}")
    return result
