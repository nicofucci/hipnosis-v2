from typing import List
from src.sonic.trance_engine import SessionStage
from src.sonic.trance_presets import get_trance_profile, TranceProfile

def compose_deep_induction(duration_min: float = 10.0, goal: str = "DEEP_TRANCE") -> List[SessionStage]:
    """
    Construye la arquitectura de 3 fases propuesta para inducción profunda.
    """
    # Resolver meta a un perfil base (para tonalidad y textura)
    base_profile = get_trance_profile(goal)
    
    total_sec = duration_min * 60
    
    # DISTRIBUCIÓN DE TIEMPO EXACTA (Timeline A/B/C)
    # A (0–120s): Inducción -> Beat 8Hz a 6Hz
    # B (120–480s): Trance estable -> Beat 6Hz a 4.5Hz
    # C (480–600s): Profundización -> Beat 4.5Hz a 4Hz (o 3Hz si goal es deep)
    
    # Si duration_min cambia, escalamos proporcionalmente
    scale = total_sec / 600.0
    tA = 120.0 * scale
    tB = 360.0 * scale # 480 - 120
    tC = 120.0 * scale # 600 - 480
    
    stages = []
    
    # --- FASE A: INDUCCIÓN (0-2 min) ---
    # "Beat percibido: 8 Hz → 6 Hz (baja progresiva)"
    stages.append(SessionStage(
        name="Phase A: Induction",
        duration_sec=tA,
        carrier_start_hz=base_profile.carrier_hz,
        carrier_end_hz=base_profile.carrier_hz,
        beat_start_hz=8.0,
        beat_end_hz=6.0,
        texture_type="pink", # Más brillo al inicio
        sub_bass_start_hz=base_profile.sub_bass_hz,
        sub_bass_end_hz=base_profile.sub_bass_hz
    ))
    
    # --- FASE B: TRANCE ESTABLE (2-8 min) ---
    # "Theta estable: 6 Hz → 4.8 Hz"
    # Menos cambios. Textura pasa a ser más suave.
    stages.append(SessionStage(
        name="Phase B: Stable Trance",
        duration_sec=tB,
        carrier_start_hz=base_profile.carrier_hz,
        carrier_end_hz=base_profile.carrier_hz * 0.995, # Micro-drift imperceptible
        beat_start_hz=6.0,
        beat_end_hz=4.8,
        texture_type="pink" if goal != "DEEP_TRANCE" else "brown", # Deepening texture
        sub_bass_start_hz=base_profile.sub_bass_hz,
        sub_bass_end_hz=base_profile.sub_bass_hz - 2.0
    ))
    
    # --- FASE C: PROFUNDIZACIÓN / SUSPENSIÓN (8-10 min) ---
    # "4.8 Hz → 4 Hz... Más espacio, menos brillo, más vacío"
    # Aquí es donde el Shimmer se apaga y el Reverb sube (manejado en TranceEngine aunque parameters son fijos por ahora)
    stages.append(SessionStage(
        name="Phase C: Deepening/Void",
        duration_sec=tC,
        carrier_start_hz=base_profile.carrier_hz * 0.995,
        carrier_end_hz=base_profile.carrier_hz * 0.99,
        beat_start_hz=4.8,
        beat_end_hz=4.0, # Slow Theta bordering Delta
        texture_type="brown", # Textura oscura
        sub_bass_start_hz=base_profile.sub_bass_hz - 2.0,
        sub_bass_end_hz=35.0 # Muy grave y físico
    ))
    
    return stages
