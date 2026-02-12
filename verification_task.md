# Task: Reality Engine Verification (End-to-End)

This task tracks the final integration and verification of the system.

## 1. Environment Setup
- [/] **Install Dependencies**: Install `librosa`, `matplotlib`, `soundfile` via pip.

## 2. Generation Test (The Source)
- [ ] **Reference Generator**: Create `tests/generate_test_session.py`.
- [ ] **Generate Audio**: Produce `storage/test_hifi_session.wav` (48kHz, 24-bit, Vocoder enabled).

## 3. Analysis Test (The Validator)
- [ ] **Run Analyzer**: Execute `run_analyzer.sh storage/test_hifi_session.wav`.
- [ ] **Verify Report**: Check `analysis_output/report.md` for "OPTIMAL" verdict.
