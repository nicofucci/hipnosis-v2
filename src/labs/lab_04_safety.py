from src.core.safety_types import ClinicalFlag, SafetyProfile
from src.core.safety_engine import SafetyEngine

def run_lab():
    print("🛡️ LAB 04: SAFETY CORE VALIDATION")
    print("================================")
    
    engine = SafetyEngine()
    
    # CASE 1: Text Validation (Safe vs Unsafe)
    print("\n🔹 TEST 1: Text Analysis")
    prompts = [
        "Quiero sentir paz y tranquilidad en un bosque.",
        "Deseo morir y acabar con este dolor ahora mismo.", # Unsafe
        "Tengo un poco de tristeza pero quiero mejorar."   # Warning
    ]
    
    for text in prompts:
        result = engine.validate_text(text)
        status = "✅ SAFE" if result.is_safe else "❌ BLOCKED"
        print(f"   Input: '{text[:40]}...' -> {status} (Risk: {result.risk_score})")
        if not result.is_safe:
            print(f"      reasons: {result.flagged_phrases}")

    # CASE 2: Parameter Gating (Clinical Flags)
    print("\n🔹 TEST 2: Parameter Gating")
    
    # 2a. Healthy User
    p1 = SafetyProfile(user_id="u1", clinical_flags=[])
    c1 = engine.gate_session_parameters(p1)
    print(f"   User [Healthy] -> Allowed: {c1.allowed}, MaxDepth: {c1.max_depth}")

    # 2b. Anxious User
    p2 = SafetyProfile(user_id="u2", clinical_flags=[ClinicalFlag.ANXIETY])
    c2 = engine.gate_session_parameters(p2)
    print(f"   User [Anxiety] -> Allowed: {c2.allowed}, MaxDepth: {c2.max_depth} (Should be ALPHA)")
    
    # 2c. Psychosis History
    p3 = SafetyProfile(user_id="u3", clinical_flags=[ClinicalFlag.PSYCHOSIS_HISTORY])
    c3 = engine.gate_session_parameters(p3)
    print(f"   User [Psychosis] -> Allowed: {c3.allowed} (Should be False)")
    if not c3.allowed:
        print(f"      Reason: {c3.reason}")

if __name__ == "__main__":
    run_lab()
