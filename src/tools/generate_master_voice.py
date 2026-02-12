import os
import requests
import json
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración
API_KEY = os.getenv("ELEVEN_API_KEY")
OUTPUT_DIR = "storage/seeds"
OUTPUT_FILE = "master_voice.wav"

# Voz base sugerida (Pre-made ElevenLabs voices)
# "Antoni" es balanceado, "Josh" es profundo.
# "21m00Tcm4TlvDq8ikWAM" -> Rachel (Default)
# "ErXwobaYiN019PkySvjV" -> Antoni (American, Well-rounded)
# "TX3LPaxmHKxFdv7VOQHJ" -> Liam (American, Articulate)
# "MF3mGyEYCl7XYWbV9V6O" -> Elli (American, Young)
# Vamos a usar 'Antoni' como base segura si no se especifica otra.
# Voz base: Josh (Deep & Calm)
# ID oficial de Josh en ElevenLabs
VOICE_ID = "TxGEqnHWrfWFTfGW9XjX" 

# Texto de inducción con pausas forzadas para cadencia hipnótica lenta
SEED_TEXT = """
Toma una respiración profunda... ... ... 
y mientras exhalas... ... 
siente como tu cuerpo... comienza a relajarse... ... ...
Mi voz... te acompañará... a un lugar de paz... y calma absoluta... ...
Todo está bien... ... Estás a salvo.
"""

def generate_master_voice():
    if not API_KEY:
        print("❌ Error: No se encontró ELEVEN_API_KEY en .env")
        print("Por favor crea un archivo .env con: ELEVEN_API_KEY=sk_...")
        return

    print("🔮 Conectando con ElevenLabs Neural Network (Deep Voice Mode)...")
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": API_KEY
    }
    
    data = {
        "text": SEED_TEXT,
        "model_id": "eleven_multilingual_v2", # Mejor para español
        "voice_settings": {
            "stability": 0.90,      # Un poco menos rígido para permitir la profundidad natural
            "similarity_boost": 0.90, # Máxima fidelidad al tono original de Josh
            "style": 0.0,           # Cero estilo para planicie hipnótica absoluta
            "use_speaker_boost": True
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            if not os.path.exists(OUTPUT_DIR):
                os.makedirs(OUTPUT_DIR)
                
            out_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
            
            with open(out_path, "wb") as f:
                f.write(response.content)
                
            print(f"✅ Voz Maestra Generada con Éxito: {out_path}")
            print("🔊 Parámetros usados: Estabilidad 95% | Estilo 10% | Modelo Multilingual v2")
        else:
            print(f"❌ Error API ({response.status_code}): {response.text}")
            
    except Exception as e:
        print(f"❌ Excepción crítica: {e}")

if __name__ == "__main__":
    generate_master_voice()
