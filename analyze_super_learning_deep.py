"""
Deep Analysis: session_super_learning_30min_LIMITLESS.wav
Runs full spectral, temporal, binaural, solfeggio, and band analysis.
"""

import sys, os, json
sys.path.insert(0, os.path.abspath("."))

import numpy as np
import librosa
import soundfile as sf
from scipy.signal import find_peaks, hilbert

AUDIO_PATH = "storage/recordings/session_super_learning_30min_LIMITLESS.wav"
OUTPUT_DIR = "storage/analysis_super_learning"
os.makedirs(OUTPUT_DIR, exist_ok=True)

SOLFEGGIO_FREQS = [174.0, 285.0, 396.0, 417.0, 528.0, 639.0, 741.0, 852.0, 888.0, 963.0]

BANDS = {
    'Sub (20-60)':      (20, 60),
    'Bass (60-250)':    (60, 250),
    'Low Mids (250-500)': (250, 500),
    'Mids (500-2k)':    (500, 2000),
    'Upper Mids (2k-4k)': (2000, 4000),
    'Presence (4k-6k)': (4000, 6000),
    'Brilliance (6k-20k)': (6000, 20000),
}

print("=" * 70)
print("🔬 DEEP ANALYSIS: session_super_learning_30min_LIMITLESS.wav")
print("=" * 70)

# ─── 1. BASIC INFO ──────────────────────────────────────
print("\n📋 AUDIO INFO")
info = sf.info(AUDIO_PATH)
print(f"  Duration:     {info.duration:.1f}s ({info.duration/60:.1f} min)")
print(f"  Sample Rate:  {info.samplerate} Hz")
print(f"  Channels:     {info.channels}")
print(f"  Format:       {info.format} / {info.subtype}")
print(f"  File Size:    {os.path.getsize(AUDIO_PATH) / (1024*1024):.1f} MB")

# ─── 2. LOAD AUDIO ──────────────────────────────────────
print("\n⏳ Loading audio (mono for analysis)...")
y_mono, sr = librosa.load(AUDIO_PATH, sr=None, mono=True)
print(f"  Loaded: {len(y_mono)} samples at {sr} Hz")

# Also load stereo for binaural
print("⏳ Loading stereo for binaural detection...")
y_stereo, sr_s = sf.read(AUDIO_PATH)
is_stereo = y_stereo.ndim == 2 and y_stereo.shape[1] >= 2
print(f"  Stereo: {'Yes' if is_stereo else 'No (mono)'}")

# ─── 3. DYNAMICS ────────────────────────────────────────
print("\n📊 DYNAMICS")
rms = np.sqrt(np.mean(y_mono**2))
peak = np.max(np.abs(y_mono))
dyn_range = 20 * np.log10(peak / (rms + 1e-10))
rms_db = 20 * np.log10(rms + 1e-10)
peak_db = 20 * np.log10(peak + 1e-10)
print(f"  RMS Level:      {rms_db:.1f} dBFS")
print(f"  Peak Level:     {peak_db:.1f} dBFS")
print(f"  Dynamic Range:  {dyn_range:.1f} dB")
print(f"  Crest Factor:   {peak / (rms + 1e-10):.2f}")

# ─── 4. BAND ENERGY ─────────────────────────────────────
print("\n🎚️ FREQUENCY BAND ENERGY")
spec = np.abs(librosa.stft(y_mono, n_fft=4096))
freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)

band_data = {}
for name, (lo, hi) in BANDS.items():
    idx = np.where((freqs >= lo) & (freqs <= hi))[0]
    if len(idx) > 0:
        energy = float(np.mean(spec[idx, :]))
        energy_db = 20 * np.log10(energy + 1e-10)
        band_data[name] = {'energy': energy, 'energy_db': energy_db}
        bar = '█' * int(max(0, (energy_db + 60) / 2))
        print(f"  {name:25s} {energy:.6f}  ({energy_db:+6.1f} dB) {bar}")

# ─── 5. DOMINANT FREQUENCIES ────────────────────────────
print("\n🎯 TOP 20 DOMINANT FREQUENCIES")
n_fft = 65536
S = np.abs(librosa.stft(y_mono, n_fft=n_fft))
mean_spec = np.mean(S, axis=1)
fft_freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

ref = np.max(mean_spec) + 1e-10
spec_db = librosa.amplitude_to_db(mean_spec, ref=ref)

peaks, props = find_peaks(spec_db, height=-30, distance=50)
if len(peaks) > 0:
    heights = props['peak_heights']
    sorted_idx = np.argsort(heights)[::-1][:20]
    for i, idx in enumerate(sorted_idx):
        f = fft_freqs[peaks[idx]]
        h = heights[idx]
        bar = '█' * int(max(0, (h + 30)))
        print(f"  {i+1:2d}. {f:8.1f} Hz  ({h:+5.1f} dB) {bar}")

# ─── 6. SOLFEGGIO DETECTION ─────────────────────────────
print("\n✨ SOLFEGGIO FREQUENCY DETECTION")
solf_results = []
for target in SOLFEGGIO_FREQS:
    idx = np.argmin(np.abs(fft_freqs - target))
    energy = float(spec_db[idx])
    detected = energy > -40
    status = "✅ DETECTED" if detected else "❌ not found"
    solf_results.append({'freq': target, 'energy_db': energy, 'detected': detected})
    bar = '█' * int(max(0, (energy + 50))) if detected else ''
    print(f"  {target:6.0f} Hz  → {energy:+6.1f} dB  {status} {bar}")

# ─── 7. BINAURAL BEAT DETECTION ─────────────────────────
print("\n🧠 BINAURAL BEAT ANALYSIS")
if is_stereo:
    L = y_stereo[:, 0]
    R = y_stereo[:, 1]
    
    # Analyze 3 sections: beginning, middle, end
    sections = {
        'Beginning (0-2min)': (0, min(int(2*60*sr_s), len(L))),
        'Middle (14-16min)': (int(14*60*sr_s), min(int(16*60*sr_s), len(L))),
        'End (28-30min)': (max(0, len(L) - int(2*60*sr_s)), len(L)),
    }
    
    for sec_name, (start, end) in sections.items():
        L_c = L[start:end]
        R_c = R[start:end]
        
        if len(L_c) < sr_s:
            print(f"  {sec_name}: Too short to analyze")
            continue
        
        H_L = hilbert(L_c)
        H_R = hilbert(R_c)
        
        phase_L = np.unwrap(np.angle(H_L))
        phase_R = np.unwrap(np.angle(H_R))
        
        phase_diff = phase_R - phase_L
        dt = 1.0 / sr_s
        inst_freq = np.diff(phase_diff) / (2 * np.pi * dt)
        
        beat_hz = float(np.median(np.abs(inst_freq)))
        
        # Classify
        state = "Unknown"
        if 0.5 <= beat_hz < 4: state = "Delta (Deep Sleep)"
        elif 4 <= beat_hz < 8: state = "Theta (Deep Meditation)"
        elif 8 <= beat_hz < 12: state = "Alpha (Relaxation)"
        elif 12 <= beat_hz < 30: state = "Beta (Focus)"
        elif beat_hz >= 30: state = "Gamma (Higher Consciousness)"
        
        corr = float(np.corrcoef(L_c, R_c)[0, 1])
        
        print(f"  {sec_name}:")
        print(f"    Beat Frequency:    {beat_hz:.2f} Hz")
        print(f"    Brainwave State:   {state}")
        print(f"    Phase Coherence:   {corr:.4f} ({corr*100:.1f}%)")
else:
    print("  ⚠️ Audio is mono — binaural analysis requires stereo")

# ─── 8. SPECTRAL CENTROID (Brightness over time) ────────
print("\n💡 SPECTRAL CHARACTERISTICS")
cent = librosa.feature.spectral_centroid(y=y_mono, sr=sr)[0]
print(f"  Spectral Centroid (mean):  {np.mean(cent):.0f} Hz (Brightness)")
print(f"  Spectral Centroid (std):   {np.std(cent):.0f} Hz")

bw = librosa.feature.spectral_bandwidth(y=y_mono, sr=sr)[0]
print(f"  Spectral Bandwidth (mean): {np.mean(bw):.0f} Hz")

rolloff = librosa.feature.spectral_rolloff(y=y_mono, sr=sr, roll_percent=0.85)[0]
print(f"  Spectral Rolloff (85%):    {np.mean(rolloff):.0f} Hz")

flatness = librosa.feature.spectral_flatness(y=y_mono)[0]
print(f"  Spectral Flatness (mean):  {np.mean(flatness):.6f} (0=tonal, 1=noise)")

# ─── 9. VOICE DETECTION ─────────────────────────────────
print("\n🎙️ VOICE ANALYSIS")
# Voice typically between 80-4000 Hz
voice_idx = np.where((freqs >= 80) & (freqs <= 4000))[0]
voice_energy = float(np.mean(spec[voice_idx, :])) if len(voice_idx) > 0 else 0
total_energy = float(np.mean(spec)) + 1e-10
voice_ratio = voice_energy / total_energy
print(f"  Voice Band Energy (80-4kHz): {voice_energy:.6f}")
print(f"  Voice/Total Ratio:           {voice_ratio:.2f} ({voice_ratio*100:.0f}%)")

# Sibilance
sib_idx = np.where((freqs >= 5000) & (freqs <= 8000))[0]
sib_energy = float(np.mean(spec[sib_idx, :])) if len(sib_idx) > 0 else 0
sib_ratio = sib_energy / total_energy
print(f"  Sibilance (5k-8kHz):         {sib_energy:.6f}")
print(f"  Sibilance Ratio:             {sib_ratio:.4f}")

if sib_ratio > 0.6:
    print(f"  ⚠️ De-Esser: RECOMMENDED (high sibilance)")
elif sib_ratio > 0.3:
    print(f"  💡 De-Esser: Gentle recommended")
else:
    print(f"  ✅ Sibilance: Normal")

# ─── 10. TEMPORAL ANALYSIS (Energy over time) ───────────
print("\n⏱️ TEMPORAL ENERGY ANALYSIS")
rms_frames = librosa.feature.rms(y=y_mono, frame_length=sr*2, hop_length=sr)[0]
n_minutes = len(rms_frames)
for i in range(0, min(n_minutes, 30)):
    bar = '█' * int(rms_frames[i] * 200)
    print(f"  Minute {i+1:2d}: {rms_frames[i]:.4f} {bar}")

# ─── 11. SUGGESTIONS ────────────────────────────────────
print("\n🔧 VOICE ENGINE SUGGESTIONS")
if sib_ratio > 0.6: print("  De-Esser:         Activate")
elif sib_ratio > 0.3: print("  De-Esser:         Gentle")
else: print("  De-Esser:         Off")

sub_e = band_data.get('Sub (20-60)', {}).get('energy', 0)
if sub_e > 0.01: print("  EQ Low Cut:       60 Hz")
else: print("  EQ Low Cut:       80 Hz")

if dyn_range > 12: print("  Compressor:       4:1")
elif dyn_range > 8: print("  Compressor:       3:1")
else: print("  Compressor:       2:1")

print("\n" + "=" * 70)
print("✅ ANALYSIS COMPLETE")
print("=" * 70)

# ─── SAVE FULL REPORT JSON ──────────────────────────────
report = {
    "audio_info": {
        "path": AUDIO_PATH,
        "duration_sec": info.duration,
        "sample_rate": info.samplerate,
        "channels": info.channels,
        "format": f"{info.format}/{info.subtype}",
    },
    "dynamics": {
        "rms_dbfs": round(rms_db, 2),
        "peak_dbfs": round(peak_db, 2),
        "dynamic_range_db": round(dyn_range, 2),
        "crest_factor": round(peak / (rms + 1e-10), 2),
    },
    "bands": {k: {'energy': round(v['energy'], 6), 'energy_db': round(v['energy_db'], 1)} for k, v in band_data.items()},
    "solfeggio": solf_results,
    "voice": {
        "voice_ratio": round(voice_ratio, 4),
        "sibilance_ratio": round(sib_ratio, 4),
    },
    "spectral": {
        "centroid_hz": round(float(np.mean(cent)), 1),
        "bandwidth_hz": round(float(np.mean(bw)), 1),
        "rolloff_hz": round(float(np.mean(rolloff)), 1),
        "flatness": round(float(np.mean(flatness)), 6),
    }
}

report_path = os.path.join(OUTPUT_DIR, "deep_analysis_report.json")
with open(report_path, "w") as f:
    json.dump(report, f, indent=2)
print(f"\n📄 Full report saved to: {report_path}")
