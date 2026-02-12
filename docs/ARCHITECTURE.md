# 🏛️ REALITY ENGINE — ARQUITECTURA DEL SISTEMA (FINAL)
**Versión:** 1.1.1 (Ready for Implementation)
**Estado:** Aprobado para Construcción
**Enfoque:** Local-First / Seguridad Clínica / Alta Fidelidad

---

## 1. MAPA DEL SISTEMA (SYSTEM MAP)

El sistema opera bajo un modelo de **Pipeline Determinista**. No hay improvisación en tiempo real durante la sesión; todo se pre-calcula, valida y renderiza antes de la reproducción para garantizar seguridad y estabilidad.

### 🟥 NÚCLEO DE CONTROL (CONTROL PLANE)
1.  **Orchestrator Core:** Coordinador central. No procesa media, solo gestiona estado y delegación.
2.  **Safety Policy Engine (EXPANDED):** "Portero" ético. Valida texto y **modula parámetros de sesión** (Gating).
3.  **Database Manager (Secure Storage):** Capa de abstracción sobre SQLite cifrado.

### 🟦 MOTORES DE GENERACIÓN (GENERATION PLANE)
4.  **Profile Engine:** Gestiona el modelo de usuario y sus vectores de evolución.
5.  **Script Engine (LLM):** Genera texto terapéutico estructurado.
6.  **Voice Engine (TTS):** Sintetiza bloques de voz a partir de ScriptDraft.
7.  **Sonic Architecture Engine (Render):** 
    *   **Render Module (Offline):** Compone, mezcla y masteriza la sesión completa a un archivo WAV.
    *   **Frequency Gen:** Sintetizador matemático de ondas cerebrales.
    *   **QA Validator:** Verificación FFT post-render.

### 🟩 CAPA DE EXPERIENCIA (DELIVERY PLANE)
8.  **Playback Engine:** Reproductor de audio de alta prioridad. Cero latencia, "Gapless", Failsafe.
9.  **Reality Interface (UI):** Interfaz visual minimalista (Tauri).
10. **Feedback Loop:** Recolección de métricas post-sesión.

---

## 2. INTERNAL API CONTRACTS (CONTRATOS DE SISTEMA)

Definición formal de las estructuras de datos que fluyen entre módulos. Implementación: Clases `Pydantic` (Python).

### 2.1 `UserProfile`
*   **Propósito:** La "verdad" sobre el usuario.
*   **Origen:** Profile Engine.
```json
{
  "user_id": "uuid",
  "name": "string",
  "history_vector": "embedding_reference",
  "clinical_flags": ["anxiety", "insomnia"]
}
```

### 2.2 `SessionPlan` (Modulado por Safety)
*   **Propósito:** El "plano arquitectónico" de una sesión específica.
*   **Origen:** Session Engine -> **Modificado por Safety Engine**.
```json
{
  "session_id": "uuid",
  "target_state": "Theta_6Hz",
  "duration_seconds": 1200,
  "safety_modulations": ["max_intensity_capped", "induction_softened"],
  "structure": [...]
}
```

### 2.3 `ScriptDraft`
*   **Propósito:** El guion textual generado y validado.
*   **Origen:** Script Engine (LLM) -> Validado por Safety Engine.
```json
{
  "session_id": "uuid",
  "segments": [
    {
      "id": "seg_01",
      "text": "...",
      "voice_params": {"speed": 0.85, "tone": "warm"}
    }
  ],
  "safety_hash": "sha256"
}
```

### 2.4 `VoiceSegment` (NUEVO)
*   **Propósito:** Un bloque de audio vocal individual sintetizado y procesado.
*   **Origen:** Voice Engine.
*   **Consumidor:** Artist / Render Engine.
```json
{
  "segment_id": "uuid",
  "file_path": "/cache/voice/seg_01.wav",
  "duration_ms": 4500,
  "is_silence": false,
  "loudness_lufs": -18.0
}
```

### 2.5 `SoundPlan` (NUEVO)
*   **Propósito:** Definición de la arquitectura sonora no verbal (frecuencias, música).
*   **Origen:** Sonic Engine (Composition Logic).
*   **Consumidor:** Render Engine.
```json
{
  "binaural_layer": {
    "carrier_freq_start": 200, "carrier_freq_end": 150,
    "beat_freq_start": 12, "beat_freq_end": 4, 
    "waveform": "sine_pure"
  },
  "ambience": {"asset_id": "rain_heavy", "volume": 0.6},
  "music": {"key": "C_Minor", "tempo": 60}
}
```

### 2.6 `SessionArtifact` (NUEVO)
*   **Propósito:** El resultado final empaquetado y listo para consumo.
*   **Origen:** Render Engine.
*   **Consumidor:** Playback Engine / Secure Storage.
```json
{
  "artifact_id": "uuid",
  "session_id": "ref_uuid",
  "file_path": "/storage/sessions/enc_session_123.wav",
  "encryption_iv": "hex_string",
  "metadata": {"duration": 1205, "file_size_mb": 45},
  "qa_status": "PASSED"
}
```

---

## 3. AUDIO ENGINEERING STANDARDS (FINAL)

Normativa estricta para garantizar calidad clínica.

### 3.1 Pipeline Estándar (48kHz End-to-End)
*   **Sample Rate:** **48,000 Hz** (Fijo en todo el pipeline para evitar aliasing en síntesis de frecuencias).
*   **Bit Depth (Proceso):** 32-bit Float.
*   **Bit Depth (Entrega):** 24-bit Integer (WAV).
*   **Canales:** Stereo (Obligatorio para efecto binaural).

### 3.2 Dynamic Chain
1.  **Voz:** Compresión suave + De-essing + EQ Correctiva.
2.  **Binaural:** Generación pura a -20dB (sutil pero efectivo).
3.  **Mix Bus:** Limitador transparente (Ceiling -1.0 dBTP).
4.  **Target Loudness:** **-16 LUFS** Integrated.

### 3.3 QA Validator & Binaural Check (NUEVO)
Cada render pasa un test automático antes de guardarse:
*   **FFT Analysis:** Verificar que existen dos picos de frecuencia distintos en L y R correspondientes a la frecuencia objetivo.
*   **Phase Check:** Garantizar que no hay cancelación de fase destructiva en la voz (correlación > 0.8).
*   **Silence Detection:** Fallar si hay silencios inesperados > 5s.

---

## 4. SAFETY POLICY ENGINE (MODULATION LAYER)

### 4.1 Parameter Gating (NUEVO)
El Safety Engine no solo censura texto, **modula la física de la sesión** basándose en el perfil.

| Condición Detectada | Acción del Gating |
| :--- | :--- |
| `flag: anxiety_high` | Limitar profundidad máxima a Alpha (evitar Theta profundo inmediato). |
| `flag: insomnia` | Forzar salida a Delta (sin despertar en Beta). |
| `history: bad_reaction` | Cambiar estilo de inducción a "Permisivo" (no autoritario). |
| `usage: >2 sessions/day` | Bloquear nueva generación (Cooldown 4h). |

### 4.2 Validaciones de Texto (Existente)
*   Regex Blacklist & Keyword Watchlist.
*   Structure Whitelist.

---

## 5. SECURE PORTABILITY LAYER (NUEVO)

### 5.1 Exportación Segura
*   Permite al usuario mover su "cerebro digital" a otro dispositivo.
*   **Formato:** `.reality` (Zip cifrado con AES-256).
*   **Contenido:** DB Dump (JSON cifrado) + Assets de Audio esenciales.
*   **Clave:** Generada al vuelo, mostrada una sola vez al usuario o derivada de frase de recuperación (BIP-39 style).

### 5.2 Backup & Rotación
*   Backup automático local de la DB cada 24h (retención: 3 últimos).
*   Borrado Seguro (Shredding): Sobreescritura de archivos antes del unlink para evitar recuperación forense.

---

## 6. ROADMAP DE FUNDACIÓN (FINAL)

### 🏳️ FASE 0: LABORATORIO DE SEGURIDAD Y AUDIO (Prioridad Única)
*   [ ] **Safety Core:** Implementar Parameter Gating y Validadores de Texto.
*   [ ] **Audio Lab:** Generador de tonos senoidales perfectos a 48kHz con validación FFT automatizada.
*   [ ] **Secure DB:** SQLite + SQLCipher setup.

### 🧱 FASE 1: NÚCLEO ARQUITECTÓNICO
*   [ ] Implementar Contratos Pydantic Completos.
*   [ ] Pipeline de Render offline con QA Check.

### 📱 FASE 2: MVP FUNCTIONAL
*   [ ] UI Tauri con reproductor seguro.

---

## 🛑 RIESGOS TÉCNICOS RESTANTES
1.  **Carga de CPU en Render:** La síntesis y mezcla a 48kHz de 20min puede tardar en máquinas viejas.
2.  **Calidad TTS en Español:** Coqui XTTS es bueno, pero requiere fine-tuning para lograr el tono "hipnótico" perfecto sin sonar robótico en frases largas.
