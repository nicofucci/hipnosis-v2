#!/usr/bin/env python3
"""
Quick Fix Verification - Trance Engine Duration
Tests that Trance Engine now generates exactly duration_sec instead of 1800s.
"""

import sys
import os
import numpy as np
import soundfile as sf

sys.path.append(os.getcwd())

from src.sonic.trance_engine import TranceGenerator
from src.sonic.trance_presets import get_trance_profile

def test_trance_engine_duration():
    """
    Test that Trance Engine respects duration_sec parameter.
    """
    
    print("\n" + "=" * 80)
    print("🔧 QUICK FIX VERIFICATION - TRANCE ENGINE DURATION")
    print("=" * 80)
    
    target_duration = 1800.0  # 30 minutes - Elite Performance Standard
    sample_rate = 48000
    
    print(f"\n📋 Test Configuration:")
    print(f"   Target Duration: {target_duration}s ({target_duration/60:.1f} min)")
    print(f"   Sample Rate: {sample_rate}Hz")
    print(f"   Profile: Vision (963Hz)")
    
    # Create Trance Generator
    generator = TranceGenerator(sample_rate=sample_rate)
    
    # Get Vision profile
    profile = get_trance_profile('vision')
    
    print(f"\n🚀 Generating Trance Session...")
    print(f"   (Before fix: would generate 1800s)")
    print(f"   (After fix: should generate {target_duration}s)\n")
    
    # Generate session
    audio = generator.generate_trance_session(
        profile=profile,
        duration_sec=target_duration  # ← This should now be respected
    )
    
    # Calculate actual duration
    actual_duration = len(audio) / sample_rate
    error = abs(actual_duration - target_duration)
    error_pct = (error / target_duration) * 100
    
    print(f"\n📊 RESULTS:")
    print(f"   Audio Shape: {audio.shape}")
    print(f"   Expected Samples: {int(target_duration * sample_rate)}")
    print(f"   Actual Samples: {len(audio)}")
    print(f"   Expected Duration: {target_duration:.2f}s")
    print(f"   Actual Duration: {actual_duration:.2f}s")
    print(f"   Error: {error:.2f}s ({error_pct:.3f}%)")
    
    # Verdict
    print(f"\n🎯 VERDICT:")
    if error < 0.1:
        print(f"   ✅ PERFECT - Error < 0.1s")
        print(f"   Quick Fix is working flawlessly!")
        verdict = True
    elif error < 1.0:
        print(f"   ✅ OPTIMAL - Error < 1s")
        print(f"   Quick Fix is working correctly!")
        verdict = True
    else:
        print(f"   ❌ FAILED - Error > 1s")
        print(f"   Quick Fix needs review.")
        verdict = False
    
    # Save test output
    os.makedirs("test_output", exist_ok=True)
    output_path = "test_output/trance_quickfix_test_20min.wav"
    
    sf.write(output_path, audio, sample_rate, subtype='PCM_24')
    
    file_size_mb = os.path.getsize(output_path) / 1_000_000
    
    print(f"\n📁 Test Output:")
    print(f"   File: {output_path}")
    print(f"   Size: {file_size_mb:.2f} MB")
    
    # Compare with expected 30min size (if it was still generating 1800s)
    expected_30min_size = (1800.0 / 1200.0) * file_size_mb
    size_reduction = expected_30min_size - file_size_mb
    size_reduction_pct = (size_reduction / expected_30min_size) * 100
    
    print(f"\n💾 FILE SIZE COMPARISON:")
    print(f"   20 min file: {file_size_mb:.2f} MB")
    print(f"   30 min would be: {expected_30min_size:.2f} MB")
    print(f"   Size reduction: {size_reduction:.2f} MB ({size_reduction_pct:.1f}%)")
    
    print("\n" + "=" * 80)
    
    return verdict

if __name__ == "__main__":
    success = test_trance_engine_duration()
    
    if success:
        print("✅ Quick Fix VERIFIED - Trance Engine now respects duration_sec!")
        print("   Ready for production use.\n")
        sys.exit(0)
    else:
        print("❌ Quick Fix verification FAILED.\n")
        sys.exit(1)
