import sys
import os
import logging
import asyncio

# Setup path
sys.path.append(os.getcwd())

from src.engines.session_engine import SessionEngine
from src.core.contracts import UserProfile, ScriptContext

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Generator")

async def main():
    print("🚀 Iniciando Generación Manual (v3.1 Specs)...")
    
    # Init Engine
    engine = SessionEngine()
    
    # Profile
    user = UserProfile(id="manual_req", name="Usuario", recents=["focus"])
    
    # Context
    ctx = ScriptContext(
        current_mood="normal",
        preferred_place="Templo de Cristal",
        pain_point="desconexión",
        miracle_desire="visión clara"
    )
    
    # Output
    os.makedirs("storage/manual", exist_ok=True)
    out_path = os.path.abspath("storage/manual/sesion_hipnosis_5min_v4.0.wav")
    
    # Run
    try:
        print("⚡ Generando sesión (Maestro Audio v4.0)...")
        engine.create_session(
            user=user,
            goal="conectar", # Triggers 963Hz Profile -> Celestial Chord
            output_path=out_path,
            context=ctx,
            use_cloud_voice=False, # Local TTS
            duration_sec=300.0 # 5 min
        )
        print(f"✅ Generación Completada: {out_path}")
    except Exception as e:
        logger.error(f"Failed: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(main())
