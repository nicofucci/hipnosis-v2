# VOICE ENGINE UPGRADE PLAN (SOTA)

## Context
User rejected the mock/robotic voice. Required: "Therapist Quality", "Indistinguishable from human", "Local if possible".

## Candidates

### 1. Kokoro v0.19 (Local / ONNX)
*   **Pros:** Native 44.1/48kHz, extremely high quality, emotional, lightweight (82M params), easy install on Py3.12 (ONNX).
*   **Cons:** Requires manual model download (.onnx + .json).
*   **Strategy:** Implement `VoiceEngineKokoro`.

### 2. Edge-TTS (Cloud Benchmark)
*   **Pros:** Perfect quality (Azure Neural), zero compute cost.
*   **Cons:** Online only.
*   **Strategy:** Use as backup/benchmark to calibrate the user's ear.

## Implementation Steps
1.  **Dependencies:** `kokoro-onnx`, `soundfile`, `edge-tts`.
2.  **Lab 02b (`src/labs/lab_02b_voice_sota.py`):**
    *   Test 1: Generate "Therapist" phrase with Edge-TTS (Spanish Neural).
    *   Test 2: Download Kokoro-82M ONNX.
    *   Test 3: Generate "Therapist" phrase with Kokoro (voice: `ef_dora` or similar).
3.  **Refinement:** Apply slowing/EQ filters from `lab_02` to these high-quality voices to reach "Hypnotic" status.
