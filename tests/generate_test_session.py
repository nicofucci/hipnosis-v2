"""
TEST SCRIPT - GENERATE HIGH FIDELITY REFERENCE SESSION
Genera un archivo de audio de 60s para validar el 'Reality Engine Analyzer'.
Features activas:
- 48kHz / 24-bit
- 888Hz Market Mode (Trance)
- Vocoder (888Hz Carrier)
- Sidechain check
- Isochronic Pulse (6Hz)
"""

import sys
import os
import logging

# Add project root to path
sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer
from src.core.contracts import MixPlan, TrackSpec, ScriptContext

logging.basicConfig(level=logging.INFO)

def generate_reference():
    output_path = "storage/test_hifi_session.wav"
    os.makedirs("storage", exist_ok=True)
    
    renderer = AudioRenderer(sample_rate=48000)
    
    # 1. Create Mix Plan with 888Hz Trance Layer
    # gen:trance:STATE_MARKET_MODE
    trance_track = TrackSpec(
        type="binaural", # Using binaural slot for trance engine
        source_type="generator",
        source_ref="gen:trance:STATE_MARKET_MODE", 
        gain_db=-3.0,
        start_ms=0,
        pan=0.0,
        loop=True,
        duck_group=1
    )
    
    plan = MixPlan(tracks=[trance_track])
    
    # 2. Script Context & Text
    # We use a clear affirmation to test Vocoder and Sidechain
    ctx = ScriptContext(
        user_name="Tester",
        current_mood="normal", # 'focused' not invalid, using 'normal'
        preferred_place="Crystal Temple",
        target_feeling="abundant" # Note: Extra fields allowed if model config allows extra, but contracts might be strict? No, extra ignored usually unless strict.
    )
    
    # Text with breaks to test sidechain release
    text = """
    Bienvenido al estado de profusion.
    
    Siente como la frecuencia de 888 hercios... activa tu resonancia.
    
    (Pausa)
    
    Tu mente subconsciente se abre ahora... a la riqueza ilimitada.
    """
    
    # 3. Render
    # Force use_cloud_voice=False (Mock) to avoiding API costs during test
    # But enabling use_vocoder=True
    renderer.render_mix(
        mix_plan=plan,
        script_text=text,
        output_path=output_path,
        context=ctx,
        use_cloud_voice=False, # Mock voice for logic test
        use_vocoder=True # Validate 888Hz modulation
    )
    
    print(f"Generated: {output_path}")

if __name__ == "__main__":
    generate_reference()
