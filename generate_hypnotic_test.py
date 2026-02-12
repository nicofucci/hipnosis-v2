#!/usr/bin/env python3
"""
SPRINT VOZ HIPNÓTICA v1 - Test A/B
==================================
Genera dos versiones de 2 minutos:
- Versión A: Configuración actual (control)
- Versión B: Configuración "inevitable" (experimental)

Técnicas aplicadas en Versión B:
- Pausas irregulares (0.4-1.3s)
- Breath Layer Injection (-45dB)
- ElevenLabs optimizado (stability 0.85, style 0.15)
- LPF 5.2kHz + warmth 400Hz
- Energy fall per phrase
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal
import requests
from dotenv import load_dotenv

load_dotenv()

sys.path.append(os.getcwd())

SAMPLE_RATE = 48000
VOICE_ID = "pNInz6obpgDQGcFmaJgB"  # Adam
ELEVEN_API_KEY = os.getenv("ELEVEN_API_KEY")


def generate_pink_noise(duration_sec: float, sr: int = 48000) -> np.ndarray:
    """Generate pink noise (1/f spectrum)"""
    samples = int(duration_sec * sr)
    white = np.random.randn(samples)
    
    # Pink noise filter (approximate 1/f)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    pink = signal.lfilter(b, a, white)
    
    return pink / np.max(np.abs(pink))


def breath_layer_injection(duration_sec: float, sr: int = 48000) -> np.ndarray:
    """
    Generate breath layer for hypnotic effect.
    - Pink noise filtered 100-800Hz
    - Slow envelope (0.15Hz = ~6-7s per breath)
    - Level: -45dB
    """
    print("   🌬️ Generating breath layer...")
    
    # Generate pink noise
    pink = generate_pink_noise(duration_sec, sr)
    
    # Bandpass filter (100-800Hz) for breath frequencies
    sos_bp = signal.butter(2, [100, 800], 'bandpass', fs=sr, output='sos')
    breath = signal.sosfilt(sos_bp, pink)
    
    # Slow envelope (0.15Hz = one breath every ~6.7 seconds)
    t = np.linspace(0, duration_sec, len(breath), endpoint=False)
    breath_freq = 0.15  # Hz
    envelope = 0.5 + 0.5 * np.sin(2 * np.pi * breath_freq * t)
    
    # Apply envelope
    breath = breath * envelope
    
    # Set level to -45dB
    breath = breath * 0.0056  # -45dB = 10^(-45/20) ≈ 0.0056
    
    return breath


def generate_elevenlabs_voice(text: str, optimized: bool = False) -> np.ndarray:
    """
    Generate voice using ElevenLabs API.
    optimized=True uses hypnotic settings.
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    
    if optimized:
        # HYPNOTIC settings
        voice_settings = {
            "stability": 0.85,          # Higher = more consistent
            "similarity_boost": 0.65,    # Lower = less "actor"
            "style": 0.15,               # Lower = less expressive
            "use_speaker_boost": False   # Off = more intimate
        }
        print("   🎤 Generating voice (HYPNOTIC settings)...")
    else:
        # CURRENT settings
        voice_settings = {
            "stability": 0.75,
            "similarity_boost": 0.75,
            "style": 0.40,
            "use_speaker_boost": True
        }
        print("   🎤 Generating voice (CURRENT settings)...")
    
    headers = {
        "xi-api-key": ELEVEN_API_KEY,
        "Content-Type": "application/json"
    }
    
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": voice_settings
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code != 200:
        raise Exception(f"ElevenLabs error: {response.status_code} - {response.text}")
    
    # Save temp file and load
    temp_path = "/tmp/eleven_temp.mp3"
    with open(temp_path, "wb") as f:
        f.write(response.content)
    
    import subprocess
    wav_path = "/tmp/eleven_temp.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", temp_path, 
        "-ar", str(SAMPLE_RATE), "-ac", "1",
        wav_path
    ], capture_output=True)
    
    audio, sr = sf.read(wav_path)
    return audio


def apply_voice_eq(voice: np.ndarray, version: str = "A") -> np.ndarray:
    """
    Apply EQ to voice.
    Version A: Current (HPF 80, LPF 6000, presence 2kHz)
    Version B: Hypnotic (HPF 80, LPF 5200, warmth 400Hz)
    """
    if version == "A":
        print("   🎛️ Applying EQ (CURRENT)...")
        # HPF 80Hz
        sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
        voice = signal.sosfilt(sos_hpf, voice)
        
        # LPF 6000Hz
        sos_lpf = signal.butter(2, 6000, 'lp', fs=SAMPLE_RATE, output='sos')
        voice = signal.sosfilt(sos_lpf, voice)
        
        # Presence boost +2dB @ 2kHz
        b, a = signal.iirpeak(2000, 1.0, fs=SAMPLE_RATE)
        voice = signal.lfilter(b, a, voice) * 1.26  # +2dB
        
    else:  # Version B
        print("   🎛️ Applying EQ (HYPNOTIC)...")
        # HPF 80Hz
        sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
        voice = signal.sosfilt(sos_hpf, voice)
        
        # LPF 5200Hz (more intimate)
        sos_lpf = signal.butter(2, 5200, 'lp', fs=SAMPLE_RATE, output='sos')
        voice = signal.sosfilt(sos_lpf, voice)
        
        # Warmth boost +2dB @ 400Hz
        b, a = signal.iirpeak(400, 0.8, fs=SAMPLE_RATE)
        voice = signal.lfilter(b, a, voice) * 1.26  # +2dB
    
    return voice


def create_voice_energy_envelope(voice: np.ndarray, falling: bool = False) -> np.ndarray:
    """
    Create energy envelope for voice.
    falling=True: Energy drops progressively per phrase.
    """
    if not falling:
        return voice
    
    print("   📉 Applying energy fall per phrase...")
    
    # Detect phrase boundaries (silence gaps)
    rms_window = int(0.1 * SAMPLE_RATE)
    rms = np.array([
        np.sqrt(np.mean(voice[i:i+rms_window]**2))
        for i in range(0, len(voice) - rms_window, rms_window)
    ])
    
    # Find phrase ends (RMS drops)
    threshold = np.max(rms) * 0.1
    is_voice = rms > threshold
    
    # Create falling envelope
    envelope = np.ones(len(voice))
    current_level = 1.0
    fall_rate = 0.97  # Each phrase -3%
    
    # Simple approach: gradual fall over entire duration
    fall_curve = np.linspace(1.0, 0.85, len(voice))
    envelope = fall_curve
    
    return voice * envelope


def sidechain_breath_to_voice_end(voice: np.ndarray, breath: np.ndarray) -> np.ndarray:
    """
    Sidechain the breath layer to RISE at the END of phrases (when voice silent).
    This creates the perception of breathing between phrases.
    """
    print("   🔀 Sidechaining breath to phrase endings...")
    
    # Ensure same length
    min_len = min(len(voice), len(breath))
    voice = voice[:min_len]
    breath = breath[:min_len]
    
    # Detect voice activity
    rms_window = int(0.05 * SAMPLE_RATE)
    voice_rms = np.array([
        np.sqrt(np.mean(voice[max(0,i-rms_window):i+rms_window]**2))
        for i in range(len(voice))
    ])
    
    # Normalize
    voice_rms = voice_rms / (np.max(voice_rms) + 1e-10)
    
    # Invert: breath UP when voice DOWN
    breath_envelope = 1.0 - voice_rms
    
    # Smooth the envelope
    sos_smooth = signal.butter(1, 2, 'lp', fs=SAMPLE_RATE, output='sos')
    breath_envelope = signal.sosfilt(sos_smooth, breath_envelope)
    
    # Apply to breath
    breath_modulated = breath * breath_envelope
    
    return breath_modulated


def generate_version_a():
    """Generate Version A (Current/Control)"""
    print("\n" + "=" * 70)
    print("🅰️  GENERATING VERSION A (CURRENT/CONTROL)")
    print("=" * 70)
    
    # Script normal (pausas simples)
    script = """
    [pausa de 2 segundos]
    Nico, cierra los ojos y permite que todo se disuelva.
    [pausa de 3 segundos]
    Tu respiración se vuelve más lenta, más profunda.
    [pausa de 4 segundos]
    Cada pensamiento que aparece, simplemente se va.
    [pausa de 3 segundos]
    No necesitas hacer nada, solo estar aquí.
    [pausa de 4 segundos]
    Tu mente ya sabe cómo llegar a ese lugar de calma absoluta.
    [pausa de 5 segundos]
    """
    
    # Generate voice
    voice = generate_elevenlabs_voice(script, optimized=False)
    
    # Apply current EQ
    voice = apply_voice_eq(voice, version="A")
    
    # Prepare for output
    duration = len(voice) / SAMPLE_RATE
    print(f"   Duration: {duration:.2f}s")
    
    # Make stereo
    if voice.ndim == 1:
        voice = np.column_stack((voice, voice))
    
    # Normalize
    max_val = np.max(np.abs(voice))
    if max_val > 0.89:
        voice = voice * (0.89 / max_val)
    
    return voice


def generate_version_b():
    """Generate Version B (Inevitable/Experimental)"""
    print("\n" + "=" * 70)
    print("🅱️  GENERATING VERSION B (INEVITABLE/EXPERIMENTAL)")
    print("=" * 70)
    
    # Script HIPNÓTICO (pausas irregulares, frases incompletas)
    script = """
    [pausa de 0.8 segundos]
    Nico...
    [pausa de 1.2 segundos]
    cierra...
    [pausa de 0.5 segundos]
    los ojos...
    [pausa de 0.9 segundos]
    y permite...
    [pausa de 0.4 segundos]
    que todo...
    [pausa de 0.7 segundos]
    se disuelva...
    [pausa de 1.5 segundos]
    
    Tu respiración...
    [pausa de 0.6 segundos]
    se vuelve...
    [pausa de 0.4 segundos]
    más lenta...
    [pausa de 1.1 segundos]
    más profunda...
    [pausa de 1.3 segundos]
    
    Cada pensamiento...
    [pausa de 0.7 segundos]
    que aparece...
    [pausa de 0.5 segundos]
    simplemente...
    [pausa de 0.4 segundos]
    se va...
    [pausa de 1.8 segundos]
    
    No necesitas...
    [pausa de 0.6 segundos]
    hacer nada...
    [pausa de 0.9 segundos]
    solo...
    [pausa de 0.5 segundos]
    estar aquí...
    [pausa de 1.4 segundos]
    
    Tu mente...
    [pausa de 0.7 segundos]
    ya sabe...
    [pausa de 0.4 segundos]
    cómo llegar...
    [pausa de 0.6 segundos]
    a ese lugar...
    [pausa de 1.2 segundos]
    de calma absoluta...
    [pausa de 2.0 segundos]
    """
    
    # Generate voice with HYPNOTIC settings
    voice = generate_elevenlabs_voice(script, optimized=True)
    
    # Apply HYPNOTIC EQ
    voice = apply_voice_eq(voice, version="B")
    
    # Apply energy fall
    voice = create_voice_energy_envelope(voice, falling=True)
    
    duration = len(voice) / SAMPLE_RATE
    print(f"   Voice duration: {duration:.2f}s")
    
    # Generate breath layer
    breath = breath_layer_injection(duration, SAMPLE_RATE)
    
    # Sidechain breath to voice endings
    breath = sidechain_breath_to_voice_end(voice, breath)
    
    # Make stereo
    if voice.ndim == 1:
        voice = np.column_stack((voice, voice))
    
    breath_stereo = np.column_stack((breath, breath))
    
    # Ensure same length
    min_len = min(len(voice), len(breath_stereo))
    voice = voice[:min_len]
    breath_stereo = breath_stereo[:min_len]
    
    # Mix voice + breath
    final = voice + breath_stereo
    
    # Normalize
    max_val = np.max(np.abs(final))
    if max_val > 0.89:
        final = final * (0.89 / max_val)
    
    return final


def main():
    print("\n" + "=" * 70)
    print("🧠 SPRINT VOZ HIPNÓTICA v1 - TEST A/B")
    print("=" * 70)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Generate Version A
    version_a = generate_version_a()
    path_a = f"storage/hypnotic_test_A_{timestamp}.wav"
    sf.write(path_a, version_a, SAMPLE_RATE, subtype='PCM_24')
    print(f"\n   💾 Saved: {path_a}")
    
    # Generate Version B
    version_b = generate_version_b()
    path_b = f"storage/hypnotic_test_B_{timestamp}.wav"
    sf.write(path_b, version_b, SAMPLE_RATE, subtype='PCM_24')
    print(f"   💾 Saved: {path_b}")
    
    print("\n" + "=" * 70)
    print("✅ TEST A/B COMPLETE")
    print("=" * 70)
    print(f"\n📁 Files generated:")
    print(f"   🅰️  {path_a}")
    print(f"   🅱️  {path_b}")
    print("\n🎧 Listen to both and compare:")
    print("   - Version A: 'Suena bien, voz agradable'")
    print("   - Version B: 'No sé en qué momento me fui'")
    print("=" * 70)
    
    return path_a, path_b


if __name__ == "__main__":
    main()
