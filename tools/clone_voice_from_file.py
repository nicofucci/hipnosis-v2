import os
import sys
import requests
import json
from dotenv import load_dotenv

# Load env variables
load_dotenv()
API_KEY = os.getenv("ELEVEN_API_KEY")

if not API_KEY:
    print("❌ Error: ELEVEN_API_KEY not found in environment.")
    sys.exit(1)

def clone_voice(file_path, name, description):
    url = "https://api.elevenlabs.io/v1/voices/add"
    
    headers = {
        "xi-api-key": API_KEY
    }
    
    print(f"🎙️ Cloning voice from: {file_path}")
    print(f"📝 Name: {name}")
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return None

    # Prepare multipart form data
    files = {
        'files': (os.path.basename(file_path), open(file_path, 'rb'), 'audio/wav')
    }
    
    data = {
        'name': name,
        'description': description,
        'labels': '{"accent": "neutral", "gender": "male", "age": "middle_aged", "use_case": "hypnosis"}'
    }

    try:
        response = requests.post(url, headers=headers, data=data, files=files)
        
        if response.status_code == 200:
            voice_id = response.json().get('voice_id')
            print(f"✅ Voice Cloned Successfully!")
            print(f"🆔 Voice ID: {voice_id}")
            return voice_id
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python clone_voice_from_file.py <file_path> <voice_name> [description]")
        sys.exit(1)
        
    file_path = sys.argv[1]
    name = sys.argv[2]
    desc = sys.argv[3] if len(sys.argv) > 3 else "Cloned from session file"
    
    clone_voice(file_path, name, desc)
