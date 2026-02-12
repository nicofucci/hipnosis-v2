# Task: Reality Engine v2.0 (Unification & Optimization)

This task tracks the migration to FastAPI mainnet and the audio engine optimizations.

## 1. Infrastructure (Web v2.0)
- [x] **Dependencies**: Install `fastapi`, `uvicorn`, `jinja2`, `python-multipart`.
- [x] **Backend**: Create `src/web/main.py` with endpoints:
    - `POST /generate`: Triggers generation.
    - `POST /analyze`: Analysis upload.
    - `GET /`: Serves the glassmorphism UI.
- [x] **Frontend**: Create `src/web/templates/index.html` and `src/web/static/glass.css`.

## 2. Synthesis Optimization (Pure & Phi)
- [x] **Oscillators Upgrade**: Refactor `src/sonic/oscillators.py` to use `np.float64`.
- [ ] **Phi Exponential**: Update `trance_engine.py` to use exponential curve peaking at 0.618.
- [ ] **3-Stage Ramp**: Implement 12->6, 6->6, 6->10 ramp logic in `trance_engine.py`.
- [ ] **Anti-Aliasing**: Ensure 100ms fade in oscillators/engine.

## 3. Analysis Integration
- [x] **Core Refactor**: Update `src/analysis/core.py` to return structured JSON.
- [x] **Feedback Loop**: Connect Generation -> Analyzer in the web UI flow.

## 4. Voice & Reality DSP
- [x] **DSP Chain**: Implement `apply_reality_dsp`. Upgrade Pitch Shift to -2.5 semitones.
- [x] **Inverse Sidechain**: Implement gain boost logic after voice segments.
- [x] **Core Controller UI**: Redesign `index.html`.
- [x] **Hotfix Backend (1800s)**: Hardcoded duration applied.
- [ ] **Reality DSP v2**: Implement Resonance, Breathing Delay, 25ms Haas in `audio_renderer.py`.
- [ ] **Trance Engine Cleanup**: Ensure `norm_time` is defined cleanly at start of stage generation.
- [x] **Scanner Restore**: Reactivate Scanner tab in `index.html`.
- [x] **Library Module**: Implement File Explorer (List/Play/Analyze) in Dashboard.
- [x] **UI Contrast**: Fix Select options CSS properly.
- [x] **Name Injection**: Verified.

## 6. v2.6 Refinements
- [ ] **Duration Hard-Lock**: Audit `audio_renderer.py` and `trance_engine.py` for 1800s enforcement.
- [ ] **10 Intentions UI**: Update dropdown and JS in `index.html` with new scripts.
- [ ] **Voice Reverb**: Add 0.3s reverb to TTS chain.
- [x] **Templates**: (Merged into Core Controller logic)

## 7. v2.7 Reconstruction
- [ ] **Audio Renderer Audit**: Limit removal & Nico Trigger implementation.
- [ ] **Trance Engine Purity**: 963Hz strict carrier & Linear Ramp check.
- [ ] **Exact Intentions**: Update HTML labels.
- [ ] **Contrast Retry**: Black background again.

## 8. v2.8 Final Polish
- [ ] **Engine Absolute Fix**: Explicit `norm_time` definition.
- [ ] **Labels v2.8**: Update `index.html`.
- [ ] **User Context**: Verify name mapping.
- [x] **Contrast v2.8**: Aggressive Black CSS.

## 9. v3.0 Aesthetic Calibration
- [ ] **Oscillators Upgrade**: EQ and Steep Filters.
- [ ] **Voice Chain v3.0**: EQ (+3dB/-6dB), LPF (Order 4), Plate Reverb.
- [ ] **Noise Purification**: 400Hz Cutoff for "Velvet" texture.
- [ ] Tarea 4.1: Sidechain Dinámico (Ducking)
- [ ] Tarea 4.2: Armonización Final (Pitch Shift)
- [ ] Tarea 4.3: Mastering (Limitador Suave)
- [x] Tarea 4.4: UX Labs - Botones de Previsualización (Voice/Sonic) [Completado: Botón de Voz añadido en V4]
- [x] Tarea 4.5: Módulo de Telepatía (639Hz + Theta 4.5Hz) [NEW] [V2 Completada: Script Avanzado + Pausas Explícitas]
- [x] Tarea 4.6: Workflow Modular [Nueva Arquitectura]
    - [x] Endpoint `/generate_voice_only` (Voz Limpia + Efectos)
    - [x] Endpoint `/generate_sonic_only` (Entramado sónico sin voz)
    - [x] Update `AudioRenderer` para soportar carga de archivos externos (`source_type='file'`)
    - [x] UI Master Mix: Inputs para archivos externos de voz y sónico
    - [x] UI: Botones "Generar Solo Voz" y "Generar Solo Sónico"

## 10. v3.1 Aesthetic Calibration (Current)
- [x] **Voice Specs**: Update ElevenLabs (Marcus ID, Sim 80%), Reverb Hall 5%, EQ 3kHz Boost.
- [x] **Artifact Removal**: Delete Isochronic Pulse (348Hz fix).
- [x] **Web Port**: Change to 8888.
## 12. Voice Engine Upgrade (ElevenLabs)
- [x] **API Integration**: Switch to `eleven_multilingual_v2` (Stability 35%, Similarity 75%).
- [x] **Nico Injection**: Implement 500ms silence anchors around "Nico" (Verified).
- [x] **DSP Chain**: Force Pitch Shift -3.0st and LPF 5kHz (Verified).


## 5. Validation & Polish
- [x] **Analyzer Metrics**: Ensure `src/analysis/core.py` returns 'Phi Ratio', 'Purity', 'State' JSON.
- [x] **Verification**: Final End-to-End run.

## 11. System Integration
- [x] **Autostart Service**: Create systemd user service `hipnosis.service`.
- [x] **Installer Script**: Create script to install and enable the service.

## 13. Audio Deconstruction Module (Lab)
- [x] **Backend Logic**: Implement `src/analysis/deconstructor.py` (Demucs + Whisper).
- [x] **API Endpoints**: Add `/decompose` and `/result` to `main.py`.
- [x] **UI**: Add "🧪 Deconstructor" tab to `index.html`.
- [x] **Integration**: Verify end-to-end flow with `tests/test_decon_integration.py`.
- [x] **History Functionality**: Persist job history to `decon_history.json` and add `GET /deconstructions`.
- [x] **History UI**: Display past jobs in new UI section.

## 14. Deconstructor Standalone App (Port 8001)
- [x] **New Service**: Create `src/decon_app/main.py` and `engine.py`.
- [x] **Storage Structure**: Implement Folder-per-stem logic (`library/{song}/{stem}/`).
- [x] **UI**: Dedicated Library UI on port 8001.
- [x] **Startup Script**: `run_decon_app.sh`.


## 15. Fix Voice Cloning File Size Error
- [x] Create implementation plan to trim reference audio
- [x] Implement `prepare_cloning_sample` helper using FFmpeg
- [x] Integrate helper into `src/decon_app/main.py`
- [x] Verify fix by attempting to clone using a large file
