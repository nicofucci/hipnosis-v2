
import sys
import os
import json
sys.path.append(os.getcwd())
from src.analysis.core import analyze_session

target = "storage/v4_RealityUser_1770222408.wav"

if not os.path.exists(target):
    print(f"File not found: {target}")
    sys.exit(1)

print(f"Analyzing {target}...")
metrics = analyze_session(target, output_dir="analysis_output/debug_last")
print(json.dumps(metrics, indent=2))
