# Audio Deconstruction Module (v2.6.1 - Lab Edition)

## Global Objective
Implement a "Deconstructor" (Lab) feature that allows the user to upload or select an audio track and separate it into its fundamental components using a non-blocking, job-based architecture.
This module is "Opt-in" and heavy dependencies are isolated.

## User Review Required
> [!IMPORTANT]
> **Heavy Dependencies**: `torch`, `demucs`, `faster-whisper`.
> These will be placed in `requirements-deconstructor.txt` to keep the core light.
> **Architecture**: Asynchronous Job Queue is required to prevent timeout on long tracks.

## Proposed Changes

### 1. Dependencies (Isolated)
Create a separate requirements file for the heavy lifting.
#### [NEW] [requirements-deconstructor.txt](file:///home/leoslo/Hipnosis/requirements-deconstructor.txt)
- `torch`, `torchaudio`
- `demucs` (Stem Separation)
- `faster-whisper` (Optimized Transcription)
- `numpy`, `scipy`, `librosa`, `soundfile`

### 2. Backend Logic (The Core)
Implement the heavy processing logic with job status tracking.
#### [NEW] [src/analysis/deconstructor.py](file:///home/leoslo/Hipnosis/src/analysis/deconstructor.py)
- **Class `DeconstructorJob`**: Manages state (`queued`, `separating`, `transcribing`, `analyzing`, `completed`, `error`).
- **Function `decompose_track`**:
    - **Step A (Demucs)**: Split into `vocals`, `music` (plus `drums`, `bass` in Quality mode).
    - **Step B (Whisper)**: Transcribe `vocals.wav` -> `transcription.json`, `segments.json`.
    - **Step C (Analysis)**: Calculate spectral energy bands (Sub, Bass, Mid, Air) and vocal metrics (Sibilance, Nasality) for `analysis_report.json`.
    - **Auto-Correction Hooks**: Suggest Voice Engine settings based on analysis (e.g., De-esser).

### 3. API Integration (Job-Based)
Expose the async workflow.
#### [MODIFY] [src/web/main.py](file:///home/leoslo/Hipnosis/src/web/main.py)
- `POST /decompose`: Accepts `file`, `mode` (quick/quality). Returns `job_id`. Starts background task.
- `GET /decompose/{job_id}`: Returns status, progress %, and current step.
- `GET /decompose/{job_id}/result`: Returns final paths and metrics.

### 4. User Interface (Tab F)
Add the "Lab" interface.
#### [NEW] [src/web/templates/index.html](file:///home/leoslo/Hipnosis/src/web/templates/index.html)
#### [MODIFY] [src/web/main.py](file:///home/leoslo/Hipnosis/src/web/main.py)
#### [MODIFY] [src/analysis/deconstructor.py](file:///home/leoslo/Hipnosis/src/analysis/deconstructor.py)
- **Tab F: 🧪 Deconstructor (Lab)**.
- **State 1 (Idle)**: Upload/Select + Mode Toggle.
- **State 2 (Processing)**: Dynamic Progress Bar + "Step: Separating Stems...".
- **State 3 (Results)**:
    - Multi-track Player (Vocals / Music).
    - Transcription Editor.
    - Frequency Analysis Cards (Sibilance, Bass Energy).
    - "Download All" button.

## Verification Plan
### Automated Tests
- `tests/test_deconstruction_job.py`: process a 10s sine wave + silence file. Verify 2 stems generated and job status 'completed'.

### Manual Verification
1.  **Dependency Check**: Ensure UI handles missing deps gracefully ("Activate Lab").
2.  **Full Flow**: Upload 30s track -> Watch Progress -> Play Stems -> Check Transcription.
