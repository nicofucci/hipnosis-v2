#!/usr/bin/env python3
"""
ENHANCE EXISTING AUDIO - Add Voice Engine v2 Components

Toma un audio existente (voz + música) y añade:
1. ✅ Solfeggio 528/639/888/963 Hz
2. ✅ Binaural Theta 6 Hz (197/203 Hz carriers)
3. ✅ DLV (Dual Layer Voice) - capa subconsciente
4. ✅ LPF Master 5.5-6 kHz
5. ✅ Target LUFS -18

IDIOMA: ESPAÑOL
"""

import os
import numpy as np
import soundfile as sf
import librosa
from scipy import signal
from pathlib import Path

SAMPLE_RATE = 48000
PHI = 0.618


def generate_solfeggio_layer(freq: float, duration_sec: float, gain_db: float = -30) -> np.ndarray:
    """Genera una capa de frecuencia solfeggio pura."""
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), dtype=np.float32)
    wave = np.sin(2 * np.pi * freq * t)
    
    # Fade in/out
    fade_samples = int(3 * SAMPLE_RATE)
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    wave[:fade_samples] *= fade_in
    wave[-fade_samples:] *= fade_out
    
    gain = 10 ** (gain_db / 20)
    return (wave * gain).astype(np.float32)


def generate_binaural_layer(carrier: float, beat: float, duration_sec: float, gain_db: float = -28) -> np.ndarray:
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
    
    gain = 10 ** (gain_db / 20)
    return np.column_stack([left * gain, right * gain]).astype(np.float32)


def create_dlv_layer(audio: np.ndarray, gain_db: float = -24, pitch_semitones: float = -2) -> np.ndarray:
    """Crea la capa de Dual Layer Voice (subconsciente)."""
    print("   🔮 Generando capa DLV...")
    
    # Pitch shift usando resampling simple
    factor = 2 ** (pitch_semitones / 12.0)
    original_len = len(audio)
    new_len = int(original_len / factor)
    
    if audio.ndim == 2:
        result_l = signal.resample(audio[:, 0], new_len)
        result_r = signal.resample(audio[:, 1], new_len)
        result = np.column_stack([result_l, result_r])
    else:
        result = signal.resample(audio, new_len)
    
    # Pad o truncar
    if len(result) < original_len:
        if result.ndim == 2:
            result = np.pad(result, ((0, original_len - len(result)), (0, 0)))
        else:
            result = np.pad(result, (0, original_len - len(result)))
    else:
        result = result[:original_len]
    
    # LPF oscuro
    sos = signal.butter(3, 4000, 'lp', fs=SAMPLE_RATE, output='sos')
    if result.ndim == 2:
        result[:, 0] = signal.sosfilt(sos, result[:, 0])
        result[:, 1] = signal.sosfilt(sos, result[:, 1])
    else:
        result = signal.sosfilt(sos, result)
    
    # Aplicar ganancia
    gain = 10 ** (gain_db / 20)
    return (result * gain).astype(np.float32)


def apply_lpf_master(audio: np.ndarray, cutoff: float = 5500) -> np.ndarray:
    """Aplica LPF de mastering."""
    sos = signal.butter(4, cutoff, 'lp', fs=SAMPLE_RATE, output='sos')
    if audio.ndim == 2:
        audio[:, 0] = signal.sosfilt(sos, audio[:, 0])
        audio[:, 1] = signal.sosfilt(sos, audio[:, 1])
    else:
        audio = signal.sosfilt(sos, audio)
    return audio


def normalize_lufs(audio: np.ndarray, target_lufs: float = -18.0) -> np.ndarray:
    """Normaliza al nivel LUFS objetivo."""
    rms = np.sqrt(np.mean(audio ** 2))
    if rms > 0:
        target_rms = 10 ** (target_lufs / 20)
        gain = min(target_rms / rms, 3.0)
        audio *= gain
    return np.clip(audio, -0.95, 0.95)


def enhance_audio(input_path: str, output_dir: str):
    """Proceso principal de enhancement."""
    print("=" * 70)
    print("🔮 ENHANCEMENT - Voice Engine v2 Components")
    print("=" * 70)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Cargar audio original
    print(f"\n📂 Cargando: {Path(input_path).name}")
    audio, sr = librosa.load(input_path, sr=SAMPLE_RATE, mono=False)
    
    if audio.ndim == 1:
        audio = np.column_stack([audio, audio])
    else:
        audio = audio.T  # (samples, channels)
    
    duration = len(audio) / SAMPLE_RATE
    print(f"   Duración: {duration:.2f}s ({duration/60:.2f} min)")
    print(f"   Sample Rate: {SAMPLE_RATE} Hz")
    
    # 2. Crear capa DLV desde el audio original
    print("\n🎙️ Fase 1: Generando DLV (Dual Layer Voice)...")
    dlv = create_dlv_layer(audio, gain_db=-24, pitch_semitones=-2)
    
    # 3. Generar capas solfeggio
    print("\n🎵 Fase 2: Generando capas Solfeggio...")
    solf_528 = generate_solfeggio_layer(528, duration, gain_db=-32)
    print("   ✅ 528 Hz (Curación)")
    solf_639 = generate_solfeggio_layer(639, duration, gain_db=-32)
    print("   ✅ 639 Hz (Conexión)")
    solf_888 = generate_solfeggio_layer(888, duration, gain_db=-30)
    print("   ✅ 888 Hz (Abundancia)")
    solf_963 = generate_solfeggio_layer(963, duration, gain_db=-30)
    print("   ✅ 963 Hz (Pineal)")
    
    # 4. Generar binaural
    print("\n🔊 Fase 3: Generando Binaural Theta...")
    binaural = generate_binaural_layer(200, 6, duration, gain_db=-28)
    print("   ✅ 200 Hz / 6 Hz Theta")
    
    # 5. Mezclar todo
    print("\n🎛️ Fase 4: Mezclando capas...")
    
    # Asegurar todas stereo y mismo largo
    def to_stereo(arr):
        if arr.ndim == 1:
            return np.column_stack([arr, arr])
        return arr
    
    max_len = len(audio)
    def pad_to(arr, length):
        if len(arr) < length:
            if arr.ndim == 2:
                return np.pad(arr, ((0, length - len(arr)), (0, 0)))
            return np.pad(arr, (0, length - len(arr)))
        return arr[:length]
    
    layers = [
        audio,                          # Original (voz + música)
        pad_to(to_stereo(dlv), max_len),  # DLV
        pad_to(to_stereo(solf_528), max_len),
        pad_to(to_stereo(solf_639), max_len),
        pad_to(to_stereo(solf_888), max_len),
        pad_to(to_stereo(solf_963), max_len),
        pad_to(binaural, max_len)
    ]
    
    mixed = np.zeros((max_len, 2), dtype=np.float32)
    for i, layer in enumerate(layers):
        mixed += layer
        print(f"   Capa {i+1}/{len(layers)} añadida")
    
    # 6. Aplicar LPF Master
    print("\n🎚️ Fase 5: Aplicando LPF Master 5.5 kHz...")
    mixed = apply_lpf_master(mixed, cutoff=5500)
    
    # 7. Normalizar
    print("\n📊 Fase 6: Normalizando a -18 LUFS...")
    mixed = normalize_lufs(mixed, target_lufs=-18.0)
    
    # 8. Guardar
    print("\n💾 Guardando archivos...")
    
    base_name = Path(input_path).stem
    output_wav = os.path.join(output_dir, f"{base_name}_enhanced_v2.wav")
    output_flac = os.path.join(output_dir, f"{base_name}_enhanced_v2.flac")
    
    sf.write(output_wav, mixed, SAMPLE_RATE, subtype='PCM_24')
    sf.write(output_flac, mixed, SAMPLE_RATE)
    
    print(f"   WAV: {output_wav}")
    print(f"   FLAC: {output_flac}")
    
    # Verificación
    peak = np.max(np.abs(mixed))
    rms = np.sqrt(np.mean(mixed ** 2))
    
    print(f"""
📊 VERIFICACIÓN:
   Duración: {len(mixed)/SAMPLE_RATE:.2f}s ({len(mixed)/SAMPLE_RATE/60:.1f} min)
   Peak: {peak:.4f} ({20*np.log10(peak+1e-10):.1f} dBFS)
   RMS: {rms:.4f} ({20*np.log10(rms+1e-10):.1f} dBFS)
""")
    
    print("=" * 70)
    print("✅ ENHANCEMENT COMPLETO")
    print("=" * 70)
    
    return output_flac


if __name__ == "__main__":
    input_path = "/home/leoslo/Hipnosis/storage/projects/bienestar_sexual_v2/original/Mejora tu bienestar sexual 1 ｜ Olvídate de los fracasos del pasado.mp3"
    output_dir = "/home/leoslo/Hipnosis/enhanced_v2_output"
    
    enhance_audio(input_path, output_dir)
