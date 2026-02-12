import sys
import os

# Ensure src is in path
sys.path.append(os.getcwd())

from src.core.contracts import (
    SessionPlan, Phase, BrainwaveTarget, 
    ScriptDraft, ScriptSegment, 
    SoundPlan, BinauralSpec, TrackSpec,
    sha256_hex, canonical_json
)
from uuid import uuid4

def run_lab():
    print("📜 LAB 06: DATA CONTRACTS VERIFICATION")
    print("======================================")
    
    # 1. Test SessionPlan & Hashing
    print("\n🔹 TEST 1: SessionPlan Integrity")
    
    phases = [
        Phase(name="induction", duration_sec=300, intensity=2),
        Phase(name="therapy", duration_sec=600, intensity=5)
    ]
    
    target = BrainwaveTarget(hz=6.0, band="Theta")
    
    # Create fixed UUID for determinism test
    fixed_sid = "00000000-0000-0000-0000-000000000000"
    
    plan_a = SessionPlan(
        session_id=fixed_sid,
        template_id="t_relax_v1",
        template_version="1.0",
        selection_reason="User Request",
        policy_set_version="2026.01.26",
        phases=phases,
        brainwave_target=target,
        entrainment_mode="binaural"
    )
    
    # Check derived property
    print(f"   Entrainment: {plan_a.entrainment_mode}")
    print(f"   Headphones Required (Derived): {plan_a.headphones_required} (Expect True)")
    
    # Check Hash
    h1 = plan_a.plan_hash
    print(f"   Plan Hash A: {h1}")
    
    # Create identical plan B to test determinism
    plan_b = SessionPlan(
        session_id=fixed_sid,
        template_id="t_relax_v1",
        template_version="1.0",
        selection_reason="User Request",
        policy_set_version="2026.01.26",
        phases=phases, # Reusing same objects, data is identical
        brainwave_target=target,
        entrainment_mode="binaural"
    )
    
    h2 = plan_b.plan_hash
    print(f"   Plan Hash B: {h2}")
    
    if h1 == h2:
        print("   ✅ Determinism Check PASSED")
    else:
        print("   ❌ Determinism Check FAILED")

    # 2. Test SoundPlan Invariants
    print("\n🔹 TEST 2: SoundPlan Logic")
    
    sound_plan = SoundPlan(
        binaural_layer=BinauralSpec(carrier_hz=200, target_beat_hz=6, waveform="sine")
    )
    
    # Valid Case
    try:
        sound_plan.validate_against_plan(plan_a)
        print("   ✅ Valid SoundPlan passed")
    except Exception as e:
        print(f"   ❌ False Positive: {e}")
        
    # Invalid Case (Mode mismatch)
    plan_invalid = plan_a.model_copy(update={"entrainment_mode": "none"})
    try:
        sound_plan.validate_against_plan(plan_invalid)
        print("   ❌ Failed to catch mismatch (None mode vs Binaural Layer)")
    except ValueError as e:
        print(f"   ✅ Correctly caught mismatch: {e}")

    # 3. Test TrackSpec Source Validation
    print("\n🔹 TEST 3: TrackSpec Validation")
    try:
        t = TrackSpec(
            type="voice", source_type="file", source_ref="C:\\Windows\\System32",
            start_ms=0, gain_db=0, pan=0, loop=False, duck_group=0
        )
        print("   ❌ Failed to block absolute path")
    except ValueError:
        print("   ✅ Correctly blocked absolute path 'C:\\'")

    try:
        t = TrackSpec(
            type="voice", source_type="file", source_ref="file:loops/rain.wav",
            start_ms=0, gain_db=0, pan=0, loop=False, duck_group=0
        )
        print("   ✅ Valid relative path accepted")
    except ValueError as e:
        print(f"   ❌ False Positive on valid path: {e}")

if __name__ == "__main__":
    run_lab()
