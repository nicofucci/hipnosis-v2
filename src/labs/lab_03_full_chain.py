import os
import json
import hashlib
import numpy as np
import soundfile as sf
import uuid
import time

# --- CONFIG ---
CACHE_DIR = r"c:\Hipnosis\storage\voice_cache"
SESSIONS_DIR = r"c:\Hipnosis\storage\sessions"
SAMPLE_RATE = 48000

# Mock TTS for Lab 03 if real one is too slow for quick verification
# Set to FALSE to try real TTS
MOCK_TTS = True 

def get_voice_cache_path(text):
    hash_object = hashlib.md5(text.encode())
    return os.path.join(CACHE_DIR, f"{hash_object.hexdigest()}.wav")

def generate_voice_segment(text):
    """
    Returns audio data (numpy array) for a text segment.
    Checks cache first.
    """
    cache_path = get_voice_cache_path(text)
    
    if os.path.exists(cache_path):
        print(f"   [CACHE BIT] Found segment: {text[:20]}...")
        data, fs = sf.read(cache_path)
        # Ensure 48k
        # (Resampling omitted for brevity in PoC, assume cache is correct)
        return data

    print(f"   [GEN] Generating segment: {text[:20]}...")
    
    if MOCK_TTS:
        # Generate pseudo-voice (band-passed noise)
        duration = len(text) * 0.1 # approx timing
        t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
        # Formants approximation (very rough)
        data = np.sin(2*np.pi*150*t) * 0.5 + np.random.normal(0, 0.05, len(t))
        # Envelope
        data *= np.exp(-1*t) 
    else:
        # Call Lab 02 logic or import it (simplified here)
        # Real implementation would call the TTS engine
        pass 
        data = np.zeros(SAMPLE_RATE) # Placeholder if MOCK=False and no lib

    sf.write(cache_path, data, SAMPLE_RATE, subtype='PCM_24')
    return data

def run_lab():
    print("🧪 LAB 03: FULL CHAIN MINI-SESSION")
    print("==================================")
    
    session_id = str(uuid.uuid4())
    print(f"🆔 Session ID: {session_id}")
    
    # 1. Session Plan (Draft)
    script = [
        {"text": "Welcome to Reality Engine.", "delay": 1.0},
        {"text": "Focus on the sound...", "delay": 5.0},
        {"text": "Drift deeper now.", "delay": 12.0}
    ]
    
    print("📋 Plan: 3 segments defined.")
    
    # 2. Render Loop (Chunks)
    voice_track_len = int(20 * SAMPLE_RATE) # Max length guess or calc
    voice_track = np.zeros(voice_track_len, dtype=np.float32)
    
    cursor = 0
    for segment in script:
        # Gating: delay
        cursor += int(segment['delay'] * SAMPLE_RATE)
        
        # Generator
        audio_chunk = generate_voice_segment(segment['text'])
        
        # Mixer (Add layer)
        if cursor + len(audio_chunk) > len(voice_track):
            # Extend track if needed
            new_len = cursor + len(audio_chunk) + SAMPLE_RATE
            new_track = np.zeros(new_len, dtype=np.float32)
            new_track[:len(voice_track)] = voice_track
            voice_track = new_track
            
        voice_track[cursor:cursor+len(audio_chunk)] += audio_chunk
        cursor += len(audio_chunk)
        
    final_duration_samples = len(voice_track) + SAMPLE_RATE # +1 sec tail
    final_duration_sec = final_duration_samples / SAMPLE_RATE
    
    print(f"🎹 Voice Track assembled. Duration: {final_duration_sec:.2f}s")
    
    # 3. Background Layer (Binaural)
    print("🌊 Generating Binaural Layer (Theta 6Hz)...")
    t = np.linspace(0, final_duration_sec, final_duration_samples, endpoint=False)
    # Carrier 200Hz, Beat 6Hz
    l_ch = np.sin(2 * np.pi * 200 * t) * 0.1
    r_ch = np.sin(2 * np.pi * 206 * t) * 0.1
    
    # 4. Final Mix
    # Resize voice to match background exactly
    voice_l = np.resize(voice_track, final_duration_samples) * 0.8 # Voice louder
    voice_r = voice_l # Center voice (mono to stereo)
    
    mix_l = voice_l + l_ch
    mix_r = voice_r + r_ch
    
    stereo_mix = np.column_stack((mix_l, mix_r))
    
    # 5. Mastering (Limiter)
    ceiling = 0.9
    peak = np.max(np.abs(stereo_mix))
    if peak > ceiling:
        print(f"   [LIMITER] Reducing gain by {ceiling/peak:.2f}")
        stereo_mix *= (ceiling / peak)
    
    # 6. Export
    filename = f"session_{session_id}.wav"
    out_path = os.path.join(SESSIONS_DIR, filename)
    sf.write(out_path, stereo_mix, SAMPLE_RATE, subtype='PCM_24')
    
    # 7. Artifact Generation
    artifact = {
        "artifact_id": str(uuid.uuid4()),
        "session_id": session_id,
        "file_path": out_path,
        "encryption_iv": "NULL_FOR_LAB",
        "metadata": {
            "duration": final_duration_sec,
            "sample_rate": SAMPLE_RATE,
            "timestamp": time.time()
        },
        "qa_status": "PASSED_LAB"
    }
    
    artifact_path = out_path + ".json"
    with open(artifact_path, 'w') as f:
        json.dump(artifact, f, indent=2)
        
    print(f"\n📦 ARTIFACT CREATED: {artifact_path}")
    print(f"✅ SESSION RENDERED: {out_path}")

if __name__ == "__main__":
    run_lab()
