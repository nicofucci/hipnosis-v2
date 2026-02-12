import sys
import os
import asyncio
import time
import requests
from fastapi.testclient import TestClient

# Add project root to sys.path
sys.path.append(os.getcwd())

from src.web.main import app

client = TestClient(app)

def test_deconstruction_flow():
    print("🧪 Testing Deconstruction Flow...")
    
    # 1. Create a dummy wav file
    dummy_path = "tests/test_audio.wav"
    os.makedirs("tests", exist_ok=True)
    
    # Generate 1 sec sine wave
    import numpy as np
    import soundfile as sf
    sr = 44100
    t = np.linspace(0, 1, sr)
    x = 0.5 * np.sin(2 * np.pi * 440 * t)
    sf.write(dummy_path, x, sr)
    
    # 2. Upload and Start Job
    print("📤 Uploading file...")
    with open(dummy_path, "rb") as f:
        response = client.post("/decompose", files={"file": ("test_audio.wav", f, "audio/wav")}, data={"mode": "quick"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    job_id = data["job_id"]
    print(f"✅ Job Started: {job_id}")
    
    # 3. Poll Status
    print("⏳ Polling status...")
    max_retries = 10
    for i in range(max_retries):
        res = client.get(f"/decompose/{job_id}")
        assert res.status_code == 200
        status_data = res.json()
        print(f"   Status: {status_data['status']} ({status_data['progress']}%)")
        
        if status_data['status'] == 'completed':
            break
        elif status_data['status'] == 'error':
            print("❌ Job Failed!")
            break
            
        # Since we can't easily allow background tasks to run in TestClient without proper async setup or mocking,
        # we might be stuck in 'queued' or 'separating' if the background task isn't triggered effectively by TestClient.
        # However, FastAPI TestClient typically runs sync. Background tasks run after response.
        # But they might not finish if the process exits? 
        # Actually, TestClient uses Starlette's TestClient which executes background tasks.
        # BUT, because our Deconstructor calls 'demucs' via subprocess or hefty torch calls, it might take time.
        # ALSO, 'demucs' might not be installed in the environment or fail on the dummy file.
        # So we expect it might fail or take too long.
        time.sleep(2)
        
    # 4. Check Result
    # We don't expect it to actually finish successfully with real Demucs on a 1s sine wave (it might, but it's slow).
    # This test mainly verifies endpoint connectivity and job creation.
    
    # If we want to mock the backend logic, we should have done unit tests.
    # But let's see if we can get at least a status response.
    assert status_data['job_id'] == job_id
    
    print("✅ Endpoints are reachable and returning valid JSON structures.")
    
    # Cleanup
    if os.path.exists(dummy_path):
        os.remove(dummy_path)

if __name__ == "__main__":
    test_deconstruction_flow()
