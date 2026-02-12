"""
LAB API 01: GENERATE SESSION (INTEGRATION TEST)
Levanta el servidor Reality Engine (Uvicorn) y realiza una petición POST completa.
Valida que el servidor responda y que los archivos se generen en disco.
"""

import subprocess
import time
import requests
import sys
import os
import signal
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s', stream=sys.stdout)

SERVER_PORT = 8000
BASE_URL = f"http://127.0.0.1:{SERVER_PORT}"

def run():
    print("--- LAB API 01: GENERATE SESSION ---")
    
    # 1. Iniciar Servidor en background
    print("🚀 Iniciando Uvicorn...")
    # Usamos shell=True para windows o lista para seguridad. Lista es mejor.
    # PYTHONPATH=. para que encuentre src
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()
    
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.server.reality_server:app", "--port", str(SERVER_PORT), "--no-server-header"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True # Para leer output como string
    )
    
    try:
        # Esperar startup con Retry
        print("⏳ Esperando arranque del servidor...")
        server_ready = False
        for i in range(10):
            try:
                r = requests.get(f"{BASE_URL}/health")
                if r.status_code == 200:
                    print("✅ Server Ready!")
                    server_ready = True
                    break
            except requests.ConnectionError:
                pass
            time.sleep(1)
            print(f"   ... esperando ({i+1}/10)")
            
        if not server_ready:
            print("❌ Server Start Valid Failed after 10s")
            # Dump output
            if process.poll() is not None:
                out, err = process.communicate()
                print("--- Server STDOUT ---")
                print(out)
                print("--- Server STDERR ---")
                print(err)
            else:
                print("Server process is still running but unresponsive.")
            return

        # 2. Generar Session
        print("🧠 Solicitando Generación de Sesión...")
        payload = {
            "user": {
                "id": "api_tester",
                "name": "Beta Tester",
                "clinical_flags": ["anxiety"],
                "recents": []
            },
            "goal": "sleep induction",
            "duration_sec": 600, # 10 min plan
            "render_max_sec": 30 # Truncar a 30s de audio
        }
        
        start_t = time.time()
        r = requests.post(f"{BASE_URL}/api/v1/generate_session", json=payload)
        end_t = time.time()
        
        print(f"   ⏱️ Tiempo de respuesta: {end_t - start_t:.2f}s")
        
        if r.status_code == 200:
            data = r.json()
            print("✅ ÉXITO API Response:")
            print(f"   Session ID: {data['session_id']}")
            print(f"   Plan Hash: {data['plan_hash']}")
            print(f"   WAV Path: {data['artifact']['wav_path']}")
            print(f"   Audit: {len(data['audit']['policy_decisions'])} decisiones")
            
            # 3. Validar Archivos en Disco
            wav_path = data['artifact']['wav_path']
            if os.path.exists(wav_path):
                size = os.path.getsize(wav_path)
                print(f"   📄 Archivo WAV verificado: {size/1024/1024:.2f} MB")
            else:
                print("   ❌ Archivo WAV no encontrado en disco.")
                
        else:
            print(f"❌ FALLO Request: {r.status_code}")
            print(f"   Body: {r.text}")
            
    finally:
        # 4. Cleanup
        print("🛑 Deteniendo Servidor...")
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
        print("🏁 Fin del Lab.")

if __name__ == "__main__":
    run()
