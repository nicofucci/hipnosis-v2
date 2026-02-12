# SESSION TEMPLATES IMPLEMENTATION (v1.1.4)

## Architecture
The Session Engine uses a Strategy Pattern to select and execute the right "Hypnosis Template".

### 1. Base Class (`src/core/session_templates.py`)
*   `HypnosisTemplate (ABC)`
    *   `id`: str
    *   `version`: str
    *   `description`: str
    *   `tags`: List[str] (e.g. ['anxiety', 'sleep'])
    *   `abstract generate_structure(duration_sec: int) -> List[Phase]`
    *   `abstract get_physics() -> (BrainwaveTarget, entrainment_mode)`

### 2. Concrete Templates
*   `ProgressiveRelaxationTemplate (v1.0)`: Classic Elman induction.
    *   Curve: Induction(15%) -> Deepener(25%) -> Therapy(50%) -> Awakening(10%).
    *   Target: Theta 6Hz.
    *   Mode: Binaural.
*   `RapidPeaceTemplate (v1.0)`: Short session for anxiety relief.
    *   Curve: Fast Induction -> Alpha Stabilization -> Grounding.
    *   Target: Alpha 10Hz (Safer for high anxiety).
    *   Mode: Isochronic (if headphones optional) or none.

### 3. Factory Logic
*   `TemplateLibrary`: Registry of templates.
*   `select_best_template(profile: SafetyProfile, duration: int) -> HypnosisTemplate`
    *   Logic: Filter by blacklisted tags (from safety profile). Pick best match for user history.
