#!/usr/bin/env python3
"""
Complete Temporal Analysis for Generated Session
Analyzes temporal structure, Phi ratio, voice activity, and pauses.
"""

import sys
import os
import numpy as np
import librosa
import soundfile as sf
from datetime import datetime

sys.path.append(os.getcwd())

def analyze_session_complete(audio_path):
    """
    Complete temporal analysis of hypnosis session.
    """
    
    print("\n" + "=" * 80)
    print("🔬 COMPLETE TEMPORAL ANALYSIS")
    print("=" * 80)
    
    # Load audio
    print(f"\n📂 Loading Audio: {audio_path}")
    y, sr = librosa.load(audio_path, sr=None, mono=False)
    
    # Handle stereo
    if y.ndim == 2:
        y_mono = np.mean(y, axis=0)
    else:
        y_mono = y
    
    duration = len(y_mono) / sr
    
    print(f"   Duration: {duration:.2f}s ({duration/60:.2f} min)")
    print(f"   Sample Rate: {sr}Hz")
    print(f"   Channels: {'Stereo' if y.ndim == 2 else 'Mono'}")
    
    # File info
    info = sf.info(audio_path)
    file_size_mb = os.path.getsize(audio_path) / 1_000_000
    print(f"   File Size: {file_size_mb:.2f} MB")
    print(f"   Bit Depth: {info.subtype}")
    
    # 1. PHI RATIO ANALYSIS
    print(f"\n📐 PHI RATIO ANALYSIS (Golden Ratio 0.618):")
    
    # Calculate RMS energy over time
    hop_length = sr  # 1 second windows
    rms = librosa.feature.rms(y=y_mono, frame_length=2048, hop_length=hop_length)[0]
    times = librosa.times_like(rms, sr=sr, hop_length=hop_length)
    
    # Find peak energy (climax point)
    peak_idx = np.argmax(rms)
    climax_time = times[peak_idx]
    climax_ratio = climax_time / duration if duration > 0 else 0
    
    phi_target = 0.618
    phi_error = abs(climax_ratio - phi_target)
    phi_compliant = phi_error < 0.1  # 10% tolerance
    
    print(f"   Climax Point: {climax_time:.2f}s ({climax_time/60:.2f} min)")
    print(f"   Climax Ratio: {climax_ratio:.3f}")
    print(f"   Phi Target: {phi_target:.3f}")
    print(f"   Error: {phi_error:.3f} ({phi_error/phi_target*100:.1f}%)")
    print(f"   Compliant: {'✅ YES' if phi_compliant else '❌ NO'}")
    
    # 2. VOICE ACTIVITY DETECTION
    print(f"\n🎤 VOICE ACTIVITY ANALYSIS:")
    
    # Simple energy-based voice activity detection
    # Threshold: 5% of max RMS
    threshold = np.max(rms) * 0.05
    voice_active = rms > threshold
    
    voice_duration = np.sum(voice_active) * (hop_length / sr)
    silence_duration = duration - voice_duration
    
    voice_percentage = (voice_duration / duration) * 100
    silence_percentage = (silence_duration / duration) * 100
    
    print(f"   Voice Active: {voice_duration:.2f}s ({voice_percentage:.1f}%)")
    print(f"   Silence/Pauses: {silence_duration:.2f}s ({silence_percentage:.1f}%)")
    
    # Detect number of pauses (transitions from active to silence)
    voice_transitions = np.diff(voice_active.astype(int))
    num_pauses = np.sum(voice_transitions == -1)
    
    print(f"   Detected Pauses: {num_pauses}")
    
    # 3. FREQUENCY ANALYSIS
    print(f"\n🎵 FREQUENCY CONTENT ANALYSIS:")
    
    # Spectral centroid (average frequency)
    spectral_centroid = librosa.feature.spectral_centroid(y=y_mono, sr=sr)[0]
    avg_centroid = np.mean(spectral_centroid)
    
    print(f"   Average Spectral Centroid: {avg_centroid:.2f}Hz")
    
    # Detect dominant frequencies (using FFT on first 10 seconds)
    segment = y_mono[:min(len(y_mono), sr * 10)]
    fft = np.fft.fft(segment)
    freqs = np.fft.fftfreq(len(segment), 1/sr)
    
    # Find peaks in positive frequencies
    positive_freqs = freqs[:len(freqs)//2]
    positive_fft = np.abs(fft[:len(fft)//2])
    
    # Get top 5 frequencies
    top_indices = np.argsort(positive_fft)[-5:][::-1]
    top_freqs = positive_freqs[top_indices]
    
    print(f"   Top 5 Dominant Frequencies:")
    for i, freq in enumerate(top_freqs, 1):
        if freq > 20 and freq < 20000:  # Audible range
            print(f"      {i}. {freq:.2f}Hz")
    
    # 4. DYNAMIC RANGE
    print(f"\n📊 DYNAMIC RANGE ANALYSIS:")
    
    rms_db = 20 * np.log10(rms + 1e-10)  # Convert to dB
    avg_db = np.mean(rms_db)
    max_db = np.max(rms_db)
    min_db = np.min(rms_db)
    dynamic_range = max_db - min_db
    
    print(f"   Average RMS: {avg_db:.2f} dB")
    print(f"   Max RMS: {max_db:.2f} dB")
    print(f"   Min RMS: {min_db:.2f} dB")
    print(f"   Dynamic Range: {dynamic_range:.2f} dB")
    
    # 5. TEMPORAL STRUCTURE
    print(f"\n⏱️  TEMPORAL STRUCTURE:")
    
    # Divide into sections (Intro, Body, Climax, Outro)
    intro_end = duration * 0.15  # First 15%
    climax_start = duration * 0.55  # Around 55%
    climax_end = duration * 0.70  # Around 70%
    
    intro_rms = np.mean(rms[times < intro_end])
    body_rms = np.mean(rms[(times >= intro_end) & (times < climax_start)])
    climax_rms = np.mean(rms[(times >= climax_start) & (times < climax_end)])
    outro_rms = np.mean(rms[times >= climax_end])
    
    print(f"   Intro (0-15%): {intro_rms:.4f} avg RMS")
    print(f"   Body (15-55%): {body_rms:.4f} avg RMS")
    print(f"   Climax (55-70%): {climax_rms:.4f} avg RMS")
    print(f"   Outro (70-100%): {outro_rms:.4f} avg RMS")
    
    # Check if climax is actually stronger
    climax_is_peak = climax_rms > body_rms and climax_rms > outro_rms
    print(f"   Climax Energy Elevated: {'✅ YES' if climax_is_peak else '⚠️ NO'}")
    
    # 6. OVERALL VERDICT
    print(f"\n" + "=" * 80)
    print("🎯 OVERALL VERDICT")
    print("=" * 80)
    
    # Scoring
    scores = []
    
    # Duration score
    target_duration = 1800.0  # 30 minutes - Elite Standard
    duration_error = abs(duration - target_duration)
    if duration_error < 1.0:
        duration_score = 100
        duration_verdict = "PERFECT"
    elif duration_error < 5.0:  # Strict 1s tolerance for Elite
        duration_verdict = "OPTIMAL"
        duration_score = 90
    elif duration_error < 10.0:
        duration_score = 75
        duration_verdict = "GOOD"
    else:
        duration_score = 50
        duration_verdict = "ACCEPTABLE"
    
    scores.append(duration_score)
    print(f"   Duration: {duration_verdict} ({duration_score}/100)")
    print(f"      Target: {target_duration:.2f}s, Actual: {duration:.2f}s, Error: {duration_error:.2f}s")
    
    # Phi score
    phi_score = 100 if phi_compliant else max(0, 100 - (phi_error / phi_target * 100))
    phi_verdict = "OPTIMAL" if phi_compliant else "NEEDS_ADJUSTMENT"
    scores.append(phi_score)
    print(f"   Phi Ratio: {phi_verdict} ({phi_score:.0f}/100)")
    
    # Voice balance score
    if 10 < voice_percentage < 30:
        balance_score = 100
        balance_verdict = "OPTIMAL"
    elif 5 < voice_percentage < 40:
        balance_score = 75
        balance_verdict = "GOOD"
    else:
        balance_score = 50
        balance_verdict = "ACCEPTABLE"
    
    scores.append(balance_score)
    print(f"   Voice/Silence Balance: {balance_verdict} ({balance_score}/100)")
    print(f"      Voice: {voice_percentage:.1f}%, Silence: {silence_percentage:.1f}%")
    
    # Dynamic range score
    if 30 < dynamic_range < 60:
        dr_score = 100
        dr_verdict = "OPTIMAL"
    elif 20 < dynamic_range < 70:
        dr_score = 75
        dr_verdict = "GOOD"
    else:
        dr_score = 50
        dr_verdict = "ACCEPTABLE"
    
    scores.append(dr_score)
    print(f"   Dynamic Range: {dr_verdict} ({dr_score}/100)")
    
    # Overall score
    overall_score = np.mean(scores)
    
    if overall_score >= 90:
        final_verdict = "✅ EXCELLENT"
    elif overall_score >= 75:
        final_verdict = "✅ GOOD"
    elif overall_score >= 60:
        final_verdict = "⚠️ ACCEPTABLE"
    else:
        final_verdict = "❌ NEEDS_IMPROVEMENT"
    
    print(f"\n   OVERALL SCORE: {overall_score:.1f}/100")
    print(f"   FINAL VERDICT: {final_verdict}")
    
    print("\n" + "=" * 80 + "\n")
    
    return {
        "duration": duration,
        "climax_time": climax_time,
        "climax_ratio": climax_ratio,
        "phi_compliant": phi_compliant,
        "voice_percentage": voice_percentage,
        "num_pauses": int(num_pauses),
        "dynamic_range_db": dynamic_range,
        "overall_score": overall_score,
        "verdict": final_verdict
    }

if __name__ == "__main__":
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
    else:
        print("Usage: python analyze_session.py <path_to_wav>")
        # audio_file = "storage/test_timestretch_20min_20260205_102051.wav"
        sys.exit(1)
    
    if not os.path.exists(audio_file):
        print(f"❌ File not found: {audio_file}")
        sys.exit(1)
    
    result = analyze_session_complete(audio_file)
    
    print("✅ Analysis Complete!")
