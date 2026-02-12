"""
REALITY ENGINE - RESEARCH SIMULATION LAB
Ejecuta escenarios de validación científica (Headless).
Genera reportes JSON que demuestran la adaptación del sistema.
"""

import time
import logging
from src.sonic.streaming import BioStreamEngine
from src.sonic.trance_presets import get_trance_profile
from src.sonic.reporting import ResearchLogger

# Silence main logger
logging.getLogger("StreamingEngine").setLevel(logging.WARNING)
logging.getLogger("Biofeedback").setLevel(logging.WARNING)

def run_scenario(scenario_name: str, profile_key: str, hrv_curve_func):
    """
    Ejecuta una sesión simulada y guarda el reporte.
    """
    print(f"\n🧪 Running Scenario: {scenario_name}...")
    
    profile = get_trance_profile(profile_key)
    engine = BioStreamEngine(sample_rate=44100, block_size=1024)
    logger_research = ResearchLogger(session_id=f"sim_{scenario_name.lower()}")
    
    # Mock Sensor (TIME COHERENCE FIX v1.1)
    # Use block counters to ensure deterministic behavior regardless of CPU speed
    block_idx = 0
    BLOCK_DURATION = 1024 / 44100.0 # ~0.023s
    
    def mock_sensor():
        nonlocal block_idx
        block_idx += 1
        elapsed = block_idx * BLOCK_DURATION
        return hrv_curve_func(elapsed)
        
    stream = engine.stream_generator(profile, bio_callback=mock_sensor, logger=logger_research)
    
    # Run for 20 seconds
    max_blocks = int(20.0 / BLOCK_DURATION)
    
    for i, _ in enumerate(stream):
        if i >= max_blocks:
            break
            
    # Save Report
    filename = f"report_{scenario_name.lower()}.json"
    logger_research.save_report(filename)
    
    print(f"✅ Report saved: {filename}")
    metrics = logger_research.calculate_metrics()
    print("   Metrics:", metrics)

# --- SCENARIOS ---

def curve_zen_master(t):
    """HRV Alto y estable (Deep Trance)"""
    return 70.0 + (t * 0.5) # Sube progresivamente

def curve_panic_attack(t):
    """HRV Colapsa a los 10s (Stress Event)"""
    if t < 5: return 50.0
    if t < 15: return 20.0 # DROP
    return 25.0 # Recovering slowly

if __name__ == "__main__":
    # Scenario A: Expansion / Zen
    run_scenario("ZEN_EXPANSION", "EXPANDIR", curve_zen_master)
    
    # Scenario B: Dissolution / Panic (Testing Safety Net)
    run_scenario("PANIC_DISSOLUTION", "DORMIR", curve_panic_attack) 
    
    print("\n🔬 Validation Complete.")
