# 🧠 Proyecto Hipnosis Frecuencial: Informe Maestro

> **Versión del Informe**: 1.0 (Fase de Producción Asíncrona)
> **Fecha**: 28 Enero 2026
> **Propósito**: Documentación técnica profunda para colaboración Inter-IA.

---

## 1. Visión y Filosofía
**Hipnosis Reality Engine** no es un generador de sonidos; es un sistema de ingeniería ontológica diseñado para inducir estados alterados de conciencia mediante **Ciencia Psicoacústica** y **Narrativa Simbólica**.

El sistema fusiona tres disciplinas:
1.  **Neuroacústica**: Uso de DSP (Procesamiento Digital de Señal) para generar ondas cerebrales (Alpha, Theta, Delta) y frecuencias de resonancia celular (Solfeggio) mediante técnicas de síntesis pura (no samples).
2.  **Psicología Simbólica**: Generación dinámica de guiones terapéuticos basados en PNL (Programación Neurolingüística) y Arquetipos, adaptados a la intención del usuario ("Abundancia", "Sanación").
3.  **Tecnología Generativa**: Uso de LLMs (Gemini/GPT) para el guión y TTS Neural de Alta Fidelidad (ElevenLabs/Chatterbox) para la voz.

---

## 2. Arquitectura del Sistema

El sistema sigue una arquitectura de **Pipeline Unidireccional** con procesamiento asíncrono.

```mermaid
graph TD
    User[Web Interface / Wizard] -->|Request (JSON)| API[FastAPI Server]
    API -->|Queue Job| Worker[Background Agent]
    
    subgraph "Core Engine (El Cerebro)"
        Worker --> SessionEngine
        SessionEngine -->|1. Generate Script| ScriptEngine[LLM Script Gen]
        SessionEngine -->|2. Design Audio| SonicEngine[Sonic Composer]
        SessionEngine -->|3. Mix Plan| MixBuilder
    end
    
    subgraph "Sonic Engine (El Corazón)"
        MixBuilder --> AudioRenderer
        AudioRenderer -->|Voice| ElevenLabs[ElevenLabs API]
        AudioRenderer -->|Layers| TranceEngine[Trance Generator DSP]
        
        TranceEngine -->|Synthesize| Oscillators[Numpy DSP]
    end
    
    AudioRenderer -->|WAV File| Storage[/storage/sessions/]
    Storage -->|Status Update| API
```

---

## 3. Módulos y Componentes

### 3.1. Web Interface (`src/web`)
*   **Stack**: HTML5, Vanilla JS, CSS Glassmorphism.
*   **Protocolo**: Comunicación Asíncrona (Polling). El cliente envía una petición, recibe un `job_id`, y consulta `/api/jobs/{id}` hasta que el estado es `completed`.
*   **UX**: Diseño inmersivo "Wizard" paso a paso para enfocar la intención del usuario antes de la generación.

### 3.2. Session Engine (`src/engines/session_engine.py`)
El director de orquesta. Recibe un perfil de usuario y una meta, y coordina a los sub-motores.
*   No genera audio ni texto directamente.
*   Delega la creación del guión y el diseño sonoro.
*   Ensambla los resultados.

### 3.3. Sonic Engine (`src/sonic/sonic_engine.py`)
El compositor. Decide *qué* debe sonar.
*   Analiza la meta (ej. "Dinero") y selecciona el **Perfil de Trance** adecuado (ej. "Abundance Flow").
*   Define la Portadora (888Hz) y el Beat Binaural (8Hz).
*   Genera un `SoundPlan` abstracto.

### 3.4. Trance Engine (`src/sonic/trance_engine.py`)
La joya de la corona psicoacústica. Un sintetizador en software escrito en Python/Numpy.
*   **Capa 1 (The Bed)**: Drone armónico generado mediante síntesis aditiva (Fundamental + 5ta + 8va) para evitar la fatiga de los tonos puros.
*   **Capa 2 (The Pulse)**: Modulación de amplitud estéreo (LFO) para crear pulsos isocrónicos/binaurales invisibles.
*   **Capa 3 (The Sub)**: Ondas senoidales puras de 30-60Hz para resonancia física.
*   **Capa 4 (The Texture)**: Ruido Rosa/Marrón filtrado con movimiento estéreo (Auto-Pan) para espacialidad.

### 3.5. Audio Renderer (`src/sonic/audio_renderer.py`)
El ingeniero de mezcla.
*   Materializa el `MixPlan`.
*   Llama a la API de **ElevenLabs** (Voz: Josh - Deep & Calm) para sintetizar el guión.
*   Invoca al `TranceEngine` para generar el fondo.
*   Mezcla las pistas con control de ganancia y limitación (Mastering suave).

---

## 4. Inventario de Archivos Clave

### Raíz del Proyecto
*   `tests/reproduce_issue.py`: Script de prueba E2E para validación de API.
*   `run_web.sh`: Launcher del servidor (Uvicorn).

### `src/sonic/` (Audio Intelligence)
*   **`oscillators.py`**: Biblioteca de bajo nivel DSP (ondas, ruido, filtros).
*   **`trance_presets.py`**: Diccionario de estados mentales (ej. `DEEP_DISSOCIATION`, `LOVE_COHERENCE`). Mapea intenciones a HZ.
*   **`trance_engine.py`**: Clase orquestadora de las 4 capas de sonido.
*   **`audio_renderer.py`**: Motor de renderizado final y cliente ElevenLabs.
*   **`mixplan_builder.py`**: Conversor de planes lógicos a instrucciones de mezcla temporal.

### `src/web/`
*   **`app.py`**: Servidor FastAPI. Maneja COLAS de trabajo (`JOBS`) y `BackgroundTasks`.

---

## 5. Detalles Técnicos Importantes

### Modelo de Datos (Contracts)
El sistema usa `Pydantic` para validar contratos estrictos entre módulos:
- `UserProfile`: Quién es el usuario.
- `ScriptContext`: Variables para la generación de texto (mood, place, pain_point).
- `SessionPlan`: Estructura lógica (Inducción -> Profundización -> Sugestión -> Despertar).
- `SoundPlan`: Qué frecuencias usar.
- `MixPlan`: Instrucciones de mezcla frame a frame.

### Generación de Voz
Originalmente usaba `Chatterbox` (Local). Ahora usa **ElevenLabs API** para calidad de producción (`use_cloud_voice=True`).
- Fallback automático: Si falla la API o no hay key, puede caer a un Mock o Chatterbox si está instalado.

### Flujo Asíncrono
Para evitar timeouts de navegador en generaciones de 20-30 segundos:
1.  POST `/api/generate...` -> Retorna `200 OK` + `job_id`.
2.  Backend inicia hilo.
3.  Frontend consulta estado cada 2s.

---

## 6. Próximos Pasos (Roadmap Colaborativo)

Para la siguiente IA que tome el proyecto, estas son las áreas de expansión:

1.  **Guiones LLM Reales**: Actualmente usamos plantillas o lógica simple. El siguiente paso lógico es integrar la API de Gemini/GPT en `ScriptEngine` para escribir guiones de hipnosis verdaderamente personalizados y creativos en tiempo real.
2.  **Multilingüe**: Adaptar el `TranceProfile` y `ScriptEngine` para soportar Inglés/Otros idiomas automáticamente.
3.  **Biofeedback**: (Futuro) Integrar input de sensores (ritmo cardíaco) para ajustar el `beat_hz` del Trance Engine en tiempo real.
4.  **Optimización DSP**: Migrar `trance_engine` a C++ o usar librerías más rápidas si se requiere generación en tiempo real (streaming) en lugar de batch.

---

*"Este informe está diseñado para facilitar la continuidad absoluta del desarrollo."*
