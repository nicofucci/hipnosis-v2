import sys
from src.core import contracts, session_templates

print("Imports successful.")

try:
    print("Testing SessionPlan instantiation...")
    plan = contracts.SessionPlan(
        template_id="test",
        template_version="1.0",
        selection_reason="test",
        policy_set_version="1.0",
        phases=[contracts.Phase(name="induction", duration_sec=60, intensity=1)],
        brainwave_target=contracts.BrainwaveTarget(hz=10.0, band="Alpha"),
        entrainment_mode="binaural"
    )
    print("SessionPlan hash:", plan.plan_hash)
except Exception as e:
    print(f"SessionPlan instantiation failed: {e}")
    sys.exit(1)

try:
    print("Testing Template Library...")
    lib = session_templates.TemplateLibrary()
    tmpl = lib.get_template("t_progressive_relax_v1")
    print(f"Got template: {tmpl.id}")
except Exception as e:
    print(f"Template Library failed: {e}")
    sys.exit(1)

try:
    print("Testing Safety validation shim...")
    # Contracts SafetyProfile has no avoidance_topics, but session_templates should now handle it
    safe_prof = contracts.SafetyProfile(user_id="u1", clinical_flags=[])
    is_safe = tmpl.validate_safety(safe_prof)
    print(f"Safety validation result: {is_safe}")
    if is_safe is True:
        print("SUCCESS: Safety validation shim passed.")
    else:
        print("FAILURE: Safety validation returned False unexpected.")
except Exception as e:
    print(f"Unexpected error in safety validation: {e}")
