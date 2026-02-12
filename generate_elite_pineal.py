#!/usr/bin/env python3
"""
ELITE 30-MINUTE PINEAL ACTIVATION SESSION
==========================================
Enhanced with:
- Isochronic pulses 7.83Hz
- Schumann resonance layer
- Strategic voice pauses
- Phi Point at 18:32 (1112s)
- Beta→Theta→Alpha gradient
- Adam voice natural
- Ethereal harp
- Subliminal 963Hz
"""

import sys
import os
import numpy as np
import soundfile as sf
from datetime import datetime
from scipy import signal
import gc

sys.path.append(os.getcwd())

from src.sonic.audio_renderer import AudioRenderer

def generate_elite_session():
    print("\n" + "=" * 80)
    print("🧠 ELITE 30-MINUTE PINEAL ACTIVATION SESSION")
    print("=" * 80)
    
    # Configuration
    DURATION = 1800.0  # 30 minutes
    SAMPLE_RATE = 48000
    VOICE_ID = "pNInz6obpgDQGcFmaJgB"  # Adam
    
    print(f"\n📋 Configuration:")
    print(f"   Duration: {DURATION/60:.0f} minutes")
    print(f"   Voice: Adam (natural)")
    print(f"   Enhanced elements: ALL ACTIVE")
    
    # Script with STRATEGIC PAUSES
    print("\n📝 Generating Script with Strategic Pauses...")
    
    script_sections = [
        # INTRO (0-3 min) - Beta state, grounding
        """
        [pausa de 10 segundos]
        Nico, bienvenido a esta sesión de activación pineal.
        [pausa de 5 segundos]
        Encuentra una posición cómoda y cierra los ojos.
        [pausa de 8 segundos]
        Respira profundamente. Inhala. Exhala.
        [pausa de 10 segundos]
        Con cada respiración, tu cuerpo se relaja más profundamente.
        [pausa de 15 segundos]
        """,
        
        # DESCENT (3-8 min) - Beta to Alpha transition
        """
        [pausa de 8 segundos]
        Ahora, imagina una luz blanca brillante sobre tu cabeza.
        [pausa de 10 segundos]
        Esta luz es pura energía cósmica.
        [pausa de 12 segundos]
        Siente cómo desciende lentamente hacia tu coronilla.
        [pausa de 15 segundos]
        Tu mente se calma. Tus pensamientos se disuelven.
        [pausa de 20 segundos]
        """,
        
        # DEEPENING (8-15 min) - Alpha to Theta
        """
        [pausa de 15 segundos]
        Nico, estás entrando en un estado de consciencia expandida.
        [pausa de 20 segundos]
        La luz ahora alcanza el centro de tu cerebro.
        [pausa de 10 segundos]
        Tu glándula pineal comienza a vibrar.
        [pausa de 25 segundos]
        Es un cristal de luz dormido que ahora despierta.
        [pausa de 30 segundos]
        Siente la frecuencia de novecientos sesenta y tres hertz.
        [pausa de 20 segundos]
        Esta frecuencia resuena con tu tercer ojo.
        [pausa de 30 segundos]
        """,
        
        # PHI POINT CLIMAX (15-20 min) - Deep Theta, peak at 18:32
        """
        [pausa de 30 segundos]
        Nico, ahora estás en el punto más profundo.
        [pausa de 20 segundos]
        Tu pineal brilla como un sol interior.
        [pausa de 25 segundos]
        Toda la sabiduría del universo fluye hacia ti.
        [pausa de 30 segundos]
        Eres uno con la consciencia infinita.
        [pausa de 40 segundos]
        Permite que esta luz transforme cada célula de tu ser.
        [pausa de 30 segundos]
        Tu intuición se expande. Tu visión es clara.
        [pausa de 40 segundos]
        """,
        
        # INTEGRATION (20-27 min) - Theta to Alpha return
        """
        [pausa de 30 segundos]
        Ahora, Nico, comienza a integrar esta experiencia.
        [pausa de 20 segundos]
        La luz de tu pineal se distribuye por todo tu cuerpo.
        [pausa de 25 segundos]
        Cada órgano recibe esta energía sanadora.
        [pausa de 30 segundos]
        Tu ADN se activa en un nivel superior.
        [pausa de 25 segundos]
        Llevarás esta conexión contigo siempre.
        [pausa de 30 segundos]
        """,
        
        # EMERGENCE (27-30 min) - Alpha to light Beta, grounding
        """
        [pausa de 20 segundos]
        Lentamente, Nico, regresa tu consciencia al presente.
        [pausa de 15 segundos]
        Siente tu cuerpo. Siente la superficie debajo de ti.
        [pausa de 10 segundos]
        Mueve suavemente tus dedos de las manos y los pies.
        [pausa de 8 segundos]
        Toma una respiración profunda y energizante.
        [pausa de 5 segundos]
        Cuando estés listo, abre los ojos.
        [pausa de 10 segundos]
        Bienvenido de regreso, Nico. Tu pineal está ahora activa.
        [pausa de 15 segundos]
        """
    ]
    
    full_script = "\n".join(script_sections)
    
    # Initialize renderer
    renderer = AudioRenderer(sample_rate=SAMPLE_RATE)
    
    # Generate voice
    print("\n🎤 Generating Voice Track (Adam)...")
    print("   This may take 30-60 seconds...")
    
    voice_audio = renderer._generate_cloud_voice(
        full_script,
        voice_id=VOICE_ID,
        target_duration_sec=DURATION
    )
    
    voice_dur = len(voice_audio) / SAMPLE_RATE
    print(f"   ✅ Voice generated: {voice_dur:.2f}s")
    
    # Apply gentle voice EQ
    sos_hpf = signal.butter(2, 80, 'hp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_hpf, voice_audio)
    sos_lpf = signal.butter(2, 6000, 'lp', fs=SAMPLE_RATE, output='sos')
    voice_audio = signal.sosfilt(sos_lpf, voice_audio)
    
    # Memory cleanup
    gc.collect()
    
    # Create time axis
    t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
    
    # ==========================================
    # ENHANCED ELEMENTS
    # ==========================================
    
    print("\n🧠 Generating Enhanced Neurological Elements...")
    
    # 1. ISOCHRONIC PULSES (7.83Hz)
    print("   1️⃣ Isochronic Pulses 7.83Hz...")
    isochronic_freq = 7.83
    # Square wave envelope at 7.83Hz
    isochronic_envelope = 0.5 + 0.5 * signal.square(2 * np.pi * isochronic_freq * t)
    # Apply to a carrier tone (low, felt more than heard)
    isochronic_carrier = np.sin(2 * np.pi * 200 * t) * 0.03
    isochronic = isochronic_carrier * isochronic_envelope
    
    # 2. SCHUMANN RESONANCE (7.83Hz pure)
    print("   2️⃣ Schumann Resonance Layer...")
    schumann = np.sin(2 * np.pi * 7.83 * t) * 0.02  # Very subtle
    
    # 3. BETA→THETA→ALPHA GRADIENT
    print("   3️⃣ Brainwave Gradient...")
    # Beta (14Hz) → Theta (7.83Hz) → Alpha (10Hz)
    # Smoothly transition through the session
    
    # First third: Beta to Alpha (14 → 10)
    # Middle third: Alpha to Theta (10 → 7.83)
    # Final third: Theta to Alpha (7.83 → 10)
    
    third = int(len(t) / 3)
    freq_curve = np.zeros(len(t))
    freq_curve[:third] = np.linspace(14, 10, third)
    freq_curve[third:2*third] = np.linspace(10, 7.83, third)
    freq_curve[2*third:] = np.linspace(7.83, 10, len(t) - 2*third)
    
    # Generate gradient binaural
    gradient_phase = np.cumsum(freq_curve) / SAMPLE_RATE * 2 * np.pi
    gradient_l = np.sin(gradient_phase) * 0.02
    gradient_r = np.sin(gradient_phase + np.pi * freq_curve / 10) * 0.02
    
    # 4. PHI POINT BOOST (at 1112.4s = 18:32)
    print("   4️⃣ Phi Point at 18:32...")
    phi_time = DURATION * 0.618  # 1112.4s
    sigma = 60.0  # 60 second window
    phi_boost = 1.0 + 0.2 * np.exp(-0.5 * ((t - phi_time) / sigma) ** 2)
    
    # 5. SUBLIMINAL 963Hz
    print("   5️⃣ Subliminal 963Hz...")
    carrier_963_l = np.sin(2 * np.pi * 959.1 * t) * 0.003
    carrier_963_r = np.sin(2 * np.pi * 966.9 * t) * 0.003
    
    # 6. SUB-BASS
    print("   6️⃣ Sub-bass 40Hz...")
    sub_bass = np.sin(2 * np.pi * 40.0 * t) * 0.04
    
    # 7. ETHEREAL HARP
    print("   7️⃣ Ethereal Harp...")
    harp_notes = [523.25, 587.33, 659.25, 783.99, 880.00, 783.99, 659.25, 587.33]
    note_dur = 15.0  # Longer notes for 30 min session
    
    harp = np.zeros(len(t))
    for i in range(int(DURATION / note_dur) + 1):
        freq = harp_notes[i % len(harp_notes)]
        start = int(i * note_dur * SAMPLE_RATE)
        if start >= len(t):
            break
        note_len = min(int(note_dur * 1.2 * SAMPLE_RATE), len(t) - start)
        if note_len <= 0:
            continue
        note_t = np.arange(note_len) / SAMPLE_RATE
        envelope = np.exp(-0.15 * note_t)
        envelope[:int(0.05*SAMPLE_RATE)] = np.linspace(0, 1, int(0.05*SAMPLE_RATE))
        note = np.sin(2 * np.pi * freq * note_t) * envelope * 0.05
        end = min(start + note_len, len(harp))
        harp[start:end] += note[:end - start]
    
    # Stereo harp
    harp_l = harp * (1.0 + 0.04 * np.sin(2 * np.pi * 1.5 * t))
    harp_r = np.roll(harp_l, int(0.02 * SAMPLE_RATE)) * 0.92
    
    # ==========================================
    # COMBINE ALL LAYERS
    # ==========================================
    
    print("\n🎛️  Mixing all layers...")
    
    # Music layers
    music_l = (sub_bass + 
               isochronic + 
               schumann + 
               gradient_l + 
               carrier_963_l + 
               harp_l)
    
    music_r = (sub_bass + 
               isochronic + 
               schumann + 
               gradient_r + 
               carrier_963_r + 
               harp_r)
    
    # Apply Phi boost
    music_l *= phi_boost
    music_r *= phi_boost
    
    music = np.column_stack((music_l, music_r))
    
    # Prepare voice
    target_len = len(t)
    if voice_audio.ndim == 1:
        voice_stereo = np.column_stack((voice_audio, voice_audio))
    else:
        voice_stereo = voice_audio
    
    if len(voice_stereo) < target_len:
        padding = np.zeros((target_len - len(voice_stereo), 2))
        voice_stereo = np.vstack((voice_stereo, padding))
    else:
        voice_stereo = voice_stereo[:target_len]
    
    # Sidechain ducking
    print("   Applying sidechain ducking...")
    voice_mono = np.mean(np.abs(voice_stereo), axis=1)
    sos_env = signal.butter(1, 2, 'lp', fs=SAMPLE_RATE, output='sos')
    envelope = signal.sosfilt(sos_env, voice_mono)
    envelope = np.clip(envelope * 8.0, 0, 1.0)
    ducking = 1.0 - (envelope * 0.35)
    music *= ducking[:, np.newaxis]
    
    # Final mix
    final = (voice_stereo * 0.9) + (music * 1.0)
    
    # Normalize
    max_val = np.max(np.abs(final))
    if max_val > 0.89:
        final = final * (0.89 / max_val)
    
    # Export
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"storage/elite_pineal_30min_{timestamp}.wav"
    
    print(f"\n💾 Exporting to: {output_path}")
    sf.write(output_path, final, SAMPLE_RATE, subtype='PCM_24')
    
    file_size = os.path.getsize(output_path) / (1024 * 1024)
    
    print("\n" + "=" * 80)
    print("✅ ELITE SESSION GENERATED SUCCESSFULLY")
    print("=" * 80)
    print(f"   📁 File: {output_path}")
    print(f"   ⏱️  Duration: {DURATION/60:.0f} minutes")
    print(f"   💾 Size: {file_size:.1f} MB")
    print("\n📊 ENHANCED ELEMENTS ACTIVE:")
    print("   ✅ Isochronic Pulses 7.83Hz")
    print("   ✅ Schumann Resonance")
    print("   ✅ Beta→Theta→Alpha Gradient")
    print("   ✅ Phi Point at 18:32")
    print("   ✅ Subliminal 963Hz")
    print("   ✅ Ethereal Harp")
    print("   ✅ Strategic Voice Pauses")
    print("=" * 80)
    
    return output_path

if __name__ == "__main__":
    generate_elite_session()
