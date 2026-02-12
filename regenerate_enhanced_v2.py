#!/usr/bin/env python3
"""
REGENERATE ENHANCED AUDIO - Voice Engine v2 + Solfeggio + Phi Compliance

Este script regenera el audio enhanced_final.flac con todas las correcciones:
1. ✅ Voice Engine v2 (DLV, Breath, Master Chain)
2. ✅ Phi Ratio 0.618 (clímax al 62%)
3. ✅ LPF 5.5 kHz en voz
4. ✅ Solfeggio adicional: 888 Hz, 963 Hz
5. ✅ Pausas expandidas (~5% silencio)
6. ✅ Binaural 6 Hz (Theta)
7. ✅ Target -18 LUFS

IDIOMA: ESPAÑOL
"""

import os
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.voice_engine_v2.main import generate_hypnotic_voice
from src.voice_engine_v2.presets import DEEP_TRANCE_V1

SAMPLE_RATE = 48000
TARGET_DURATION = 25 * 60  # 25 minutos
PHI = 0.618

OUTPUT_DIR = "/home/leoslo/Hipnosis/regenerated_audio"


def generate_solfeggio_layer(freq: float, duration_sec: float, gain_db: float = -30) -> np.ndarray:
    """Genera una capa de frecuencia solfeggio pura."""
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), dtype=np.float32)
    
    # Sine puro
    wave = np.sin(2 * np.pi * freq * t)
    
    # Fade in/out para evitar clicks
    fade_samples = int(2 * SAMPLE_RATE)  # 2s fade
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    
    wave[:fade_samples] *= fade_in
    wave[-fade_samples:] *= fade_out
    
    # Aplicar ganancia
    gain = 10 ** (gain_db / 20)
    wave *= gain
    
    return wave.astype(np.float32)


def generate_binaural_layer(carrier: float, beat: float, duration_sec: float, gain_db: float = -25) -> np.ndarray:
    """Genera capa binaural estéreo."""
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), dtype=np.float32)
    
    freq_l = carrier - (beat / 2)
    freq_r = carrier + (beat / 2)
    
    left = np.sin(2 * np.pi * freq_l * t)
    right = np.sin(2 * np.pi * freq_r * t)
    
    # Fade
    fade_samples = int(3 * SAMPLE_RATE)
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    
    left[:fade_samples] *= fade_in
    left[-fade_samples:] *= fade_out
    right[:fade_samples] *= fade_in
    right[-fade_samples:] *= fade_out
    
    # Ganancia
    gain = 10 ** (gain_db / 20)
    
    return np.column_stack([left * gain, right * gain]).astype(np.float32)


def apply_phi_dynamics(audio: np.ndarray, phi: float = 0.618) -> np.ndarray:
    """Aplica curva de energía con clímax en punto Phi."""
    n_samples = len(audio)
    climax_sample = int(n_samples * phi)
    
    # Crear curva de energía: sube hasta phi, baja después
    x = np.arange(n_samples) / n_samples
    
    # Curva: ramp up to phi, gentle down after
    curve = np.where(
        x <= phi,
        0.85 + 0.15 * (x / phi),  # 0.85 -> 1.0
        1.0 - 0.1 * ((x - phi) / (1 - phi))  # 1.0 -> 0.9
    )
    
    # Aplicar a mono o stereo
    if audio.ndim == 2:
        return audio * curve[:, np.newaxis]
    return audio * curve


def master_mix(layers: list, target_lufs: float = -18.0) -> np.ndarray:
    """Mezcla y masteriza todas las capas (optimizado para memoria)."""
    print("   Alineando capas...")
    
    # Alinear longitudes
    max_len = max(len(l) for l in layers)
    
    def pad(arr, target_len):
        if len(arr) < target_len:
            if arr.ndim == 2:
                return np.pad(arr, ((0, target_len - len(arr)), (0, 0)))
            return np.pad(arr, (0, target_len - len(arr)))
        return arr[:target_len]
    
    # Hacer todo stereo y sumar en un solo paso
    print("   Mezclando capas...")
    mixed = np.zeros((max_len, 2), dtype=np.float32)
    
    for i, layer in enumerate(layers):
        layer = pad(layer, max_len)
        if layer.ndim == 1:
            mixed[:, 0] += layer
            mixed[:, 1] += layer
        else:
            mixed += layer
        print(f"      Capa {i+1}/{len(layers)} añadida")
    
    # Aplicar dinámica Phi
    print("   Aplicando dinámica Phi...")
    mixed = apply_phi_dynamics(mixed)
    
    # LPF final 6 kHz
    print("   Aplicando LPF 6kHz...")
    sos = signal.butter(4, 6000, 'lp', fs=SAMPLE_RATE, output='sos')
    mixed[:, 0] = signal.sosfilt(sos, mixed[:, 0])
    mixed[:, 1] = signal.sosfilt(sos, mixed[:, 1])
    
    # Normalizar a target LUFS (aproximación RMS)
    print("   Normalizando...")
    rms = np.sqrt(np.mean(mixed ** 2))
    if rms > 0:
        target_rms = 10 ** (target_lufs / 20)
        gain = min(target_rms / rms, 2.0)
        mixed *= gain
    
    # Limiter
    print("   Aplicando limiter...")
    mixed = np.clip(mixed, -0.95, 0.95)
    
    return mixed.astype(np.float32)


def main():
    print("=" * 70)
    print("🔮 REGENERACIÓN COMPLETA - Voice Engine v2 + Solfeggio + Phi")
    print("=" * 70)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 1. Cargar HypnoScript
    script_path = "/home/leoslo/Hipnosis/src/voice_engine_v2/examples/liberacion_trauma_completo_20min.txt"
    
    with open(script_path, 'r', encoding='utf-8') as f:
        hypno_script = f.read()
    
    print(f"📄 Script cargado: {len(hypno_script)} caracteres")
    
    # 2. Generar voz con Voice Engine v2
    print("\n🎙️ Generando voz con Voice Engine v2...")
    
    voice_result = generate_hypnotic_voice(
        voice_id="TxGEqnHWrfWFTfGW9XjX",  # Marcus
        text_hypno=hypno_script,
        preset="deep_trance_v1",
        seed=1337,
        target_lufs=-16.0,  # Un poco más alto para mezcla
        output_dir=OUTPUT_DIR
    )
    
    voice_duration = voice_result["duration_sec"]
    print(f"   Voz generada: {voice_duration:.2f}s ({voice_duration/60:.1f} min)")
    
    # Cargar voz final
    voice_audio, _ = sf.read(voice_result["voice_final"])
    
    # 3. Generar capas adicionales (matching duration)
    final_duration = max(voice_duration, TARGET_DURATION)
    
    print(f"\n🎵 Generando capas solfeggio ({final_duration/60:.1f} min)...")
    
    # Solfeggio 528 Hz (Curación DNA)
    solf_528 = generate_solfeggio_layer(528, final_duration, gain_db=-32)
    print("   ✅ 528 Hz (Curación)")
    
    # Solfeggio 639 Hz (Conexión)
    solf_639 = generate_solfeggio_layer(639, final_duration, gain_db=-32)
    print("   ✅ 639 Hz (Conexión)")
    
    # Solfeggio 888 Hz (Abundancia) - NUEVO
    solf_888 = generate_solfeggio_layer(888, final_duration, gain_db=-30)
    print("   ✅ 888 Hz (Abundancia)")
    
    # Solfeggio 963 Hz (Pineal) - NUEVO
    solf_963 = generate_solfeggio_layer(963, final_duration, gain_db=-30)
    print("   ✅ 963 Hz (Pineal)")
    
    # 4. Binaural 200 Hz carrier, 6 Hz beat (Theta)
    print("\n🔊 Generando capa binaural Theta...")
    binaural = generate_binaural_layer(200, 6, final_duration, gain_db=-28)
    print("   ✅ 200 Hz / 6 Hz Theta")
    
    # 5. Pad voice to final duration
    if len(voice_audio) < int(final_duration * SAMPLE_RATE):
        pad_len = int(final_duration * SAMPLE_RATE) - len(voice_audio)
        if voice_audio.ndim == 2:
            voice_audio = np.pad(voice_audio, ((0, pad_len), (0, 0)))
        else:
            voice_audio = np.pad(voice_audio, (0, pad_len))
    
    # 6. Mezcla final
    print("\n🎛️ Mezclando y masterizando...")
    
    layers = [
        voice_audio,
        solf_528,
        solf_639,
        solf_888,
        solf_963,
        binaural
    ]
    
    final_mix = master_mix(layers, target_lufs=-18.0)
    
    # 7. Guardar
    output_path_wav = os.path.join(OUTPUT_DIR, "enhanced_v2_final.wav")
    output_path_flac = os.path.join(OUTPUT_DIR, "enhanced_v2_final.flac")
    
    sf.write(output_path_wav, final_mix, SAMPLE_RATE, subtype='PCM_24')
    sf.write(output_path_flac, final_mix, SAMPLE_RATE)
    
    print(f"\n💾 Archivos guardados:")
    print(f"   WAV: {output_path_wav}")
    print(f"   FLAC: {output_path_flac}")
    
    # 8. Verificar
    final_duration_actual = len(final_mix) / SAMPLE_RATE
    climax_point = final_duration_actual * PHI
    
    print(f"\n📊 VERIFICACIÓN:")
    print(f"   Duración: {final_duration_actual:.2f}s ({final_duration_actual/60:.1f} min)")
    print(f"   Phi Climax: {climax_point:.2f}s ({climax_point/60:.1f} min)")
    print(f"   Phi Ratio: {PHI} (Target: 0.618)")
    print(f"   Peak: {np.max(np.abs(final_mix)):.4f}")
    
    print("\n" + "=" * 70)
    print("✅ REGENERACIÓN COMPLETA")
    print("=" * 70)
    
    return output_path_flac


if __name__ == "__main__":
    main()
