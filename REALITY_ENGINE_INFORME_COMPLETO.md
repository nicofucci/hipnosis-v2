# REALITY ENGINE v5.0 - INFORME TÉCNICO COMPLETO
## Sistema de Hipnosis con Inyección de Frecuencias Neuronales

**Fecha de Generación:** 2026-02-06
**Versión del Sistema:** 5.0 Elite
**Autor:** Reality Engine Development Team

---

# ÍNDICE

1. Arquitectura del Sistema
2. Estructura de Archivos
3. Motor de Voz (Voice Engine)
4. Motor de Frecuencias (Frequency Engine)
5. Perfiles de Estado Mental (Trance Presets)
6. Generación de Audio
7. Sistema de Análisis
8. Configuración de Audio Óptima
9. Frecuencias y Su Propósito
10. APIs y Dependencias
11. Recomendaciones de Mejora

---

# 1. ARQUITECTURA DEL SISTEMA

## 1.1 Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────────┐
│                    REALITY ENGINE v5.0                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐    │
│  │ Voice Engine │     │ Trance Engine│     │ Analysis     │    │
│  │ (ElevenLabs) │     │ (Frequencies)│     │ Scanner      │    │
│  └──────┬───────┘     └──────┬───────┘     └──────┬───────┘    │
│         │                     │                    │            │
│         ▼                     ▼                    ▼            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   Audio Renderer                          │  │
│  │  - Mixing                                                 │  │
│  │  - Sidechain Ducking                                      │  │
│  │  - EQ Processing                                          │  │
│  │  - Normalization                                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│                              ▼                                  │
│                   ┌──────────────────┐                         │
│                   │   WAV Output     │                         │
│                   │   (24-bit PCM)   │                         │
│                   └──────────────────┘                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## 1.2 Flujo de Datos

1. **Script de Hipnosis** → Se procesa con pausas estratégicas
2. **Voice Engine** → Genera audio de voz (ElevenLabs API)
3. **Trance Engine** → Genera capas de frecuencias
4. **Audio Renderer** → Mezcla todas las capas con sidechain
5. **Analysis Scanner** → Valida calidad del audio generado

---

# 2. ESTRUCTURA DE ARCHIVOS

## 2.1 Directorio Principal: `/home/leoslo/Hipnosis/`

```
Hipnosis/
├── src/
│   ├── core/
│   │   └── contracts.py          # Modelos de datos (Pydantic)
│   ├── sonic/
│   │   ├── audio_renderer.py     # Renderizado y mezcla de audio
│   │   ├── trance_engine.py      # Generador de frecuencias
│   │   ├── trance_presets.py     # Perfiles de estado mental
│   │   ├── oscillators.py        # Osciladores de frecuencia
│   │   └── music_theory.py       # Teoría musical
│   ├── analysis/
│   │   ├── core.py               # Analizador principal
│   │   ├── temporal.py           # Análisis estructural
│   │   ├── spectral.py           # Análisis de frecuencias
│   │   └── voice.py              # Análisis de voz
│   ├── engines/
│   │   └── voice_lab.py          # Procesador de voz ElevenLabs
│   └── web/
│       └── main.py               # API FastAPI
├── tests/
│   └── analyze_session.py        # Script de auditoría completa
├── storage/                      # Archivos de audio generados
├── generate_elite_pineal.py      # Generador de sesión Elite
└── requirements.txt              # Dependencias Python
```

## 2.2 Archivos Clave y Su Función

| Archivo | Función | Líneas Clave |
|---------|---------|--------------|
| `contracts.py` | Define `ScriptContext` con `user_name` | L100: `user_name: str = Field(default="User", min_length=1)` |
| `audio_renderer.py` | Renderiza voz + frecuencias | L189: `_generate_cloud_voice()` |
| `trance_presets.py` | Define genomas de sonido | L64-80: `GENOME_PURE`, `GENOME_COMFORT` |
| `trance_engine.py` | Genera binaurales y texturas | `generate_trance_session()` |
| `analyze_session.py` | Audita calidad del audio | Phi ratio, dynamic range, frequencies |

---

# 3. MOTOR DE VOZ (VOICE ENGINE)

## 3.1 Proveedor: ElevenLabs API

**Endpoint:** `https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`

**Autenticación:** Header `xi-api-key`

## 3.2 Voces Disponibles

| Voice ID | Nombre | Idioma | Uso Recomendado |
|----------|--------|--------|-----------------|
| `pNInz6obpgDQGcFmaJgB` | **Adam** | Español (nativo) | ✅ SELECCIONADA |
| `TxGEqnHWrfWFTfGW9XjX` | Liam | Inglés | Acento no nativo |
| `ErXwobaYiN019PkySvjV` | Antoni | Español | Alternativa |

## 3.3 Parámetros de Voz

```python
{
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.75,
        "similarity_boost": 0.75,
        "style": 0.4,
        "use_speaker_boost": true
    }
}
```

## 3.4 Procesamiento de Voz Post-Generación

```python
# High-Pass Filter (remover frecuencias bajas/mud)
HPF: 80Hz, Butterworth 2nd order

# Presence Boost (claridad)
Peak EQ: 2000-2500Hz, Q=1.0, +2dB

# Low-Pass Filter (remover sibilancia)
LPF: 6000Hz, Butterworth 2nd order
```

## 3.5 Sistema de Pausas

El sistema soporta etiquetas de pausa en el script:

```
[pausa de X segundos]
[pausa de X minutos]
```

Estas pausas se procesan y se convierten en silencio real durante la generación.

---

# 4. MOTOR DE FRECUENCIAS (FREQUENCY ENGINE)

## 4.1 Capas de Frecuencia

### Capa 1: Binaural Beat (Entrainment Principal)
```python
freq_left = carrier_hz - (beat_hz / 2)
freq_right = carrier_hz + (beat_hz / 2)
```

| Carrier | Beat | Resultado |
|---------|------|-----------|
| 963Hz | 7.83Hz | Pineal + Theta entrainment |
| 528Hz | 10Hz | Healing + Alpha |
| 639Hz | 6Hz | Communication + Theta |

### Capa 2: Isochronic Tones
```python
# Pulso cuadrado o sinusoidal a frecuencia de beat
envelope = 0.5 + 0.5 * np.sin(2 * np.pi * isochronic_freq * t)
isochronic = carrier * envelope
```

**Ventaja:** Funciona sin auriculares (a diferencia de binaurales)

### Capa 3: Schumann Resonance
```python
schumann = np.sin(2 * np.pi * 7.83 * t) * amplitude
```

**Propósito:** Sincronización con el campo electromagnético terrestre

### Capa 4: Sub-Bass Anchor
```python
sub_bass = np.sin(2 * np.pi * 40.0 * t) * 0.04-0.10
```

**Propósito:** Ancla corporal, sentido más que escuchado

### Capa 5: Música Ambiental
Opciones probadas:
- **Piano pentatónico** (notas separadas)
- **Cuencos tibetanos** (resonancia larga)
- **Arpa etérea** ✅ (seleccionada)
- **Pad continuo** (textura envolvente)

---

# 5. PERFILES DE ESTADO MENTAL (TRANCE PRESETS)

## 5.1 Sound Genomes

Cada genoma define características del sonido:

```python
@dataclass
class SoundGenome:
    density: float      # 0-1, cantidad de capas
    brightness: float   # 0-1, contenido de altas frecuencias
    motion: float       # 0-1, cantidad de modulación
    coherence: float    # 0-1, armonía musical
    gravity: float      # 0-1, peso/ligereza del sonido
```

### GENOME_PURE (Spectral Purity)
```python
density=0.2, brightness=0.9, motion=0.1, coherence=1.0, gravity=0.2
```
**Problema:** brightness=0.9 causa zumbido molesto

### GENOME_COMFORT (Auditory Comfort) ✅
```python
density=0.5, brightness=0.4, motion=0.15, coherence=0.95, gravity=0.6
```
**Resultado:** Más cálido, menos harsh

## 5.2 Trance Profiles

| Profile Key | Carrier | Beat | Genoma | Uso |
|-------------|---------|------|--------|-----|
| `STATE_VISION` | 963Hz | 7.83Hz | PURE | Pineal activation |
| `STATE_VISION_COMFORT` | 963Hz | 7.83Hz | COMFORT | Pineal cómodo |
| `STATE_HEALING` | 528Hz | 10Hz | PLASTICITY | Sanación |
| `STATE_TELEPATHY` | 639Hz | 6Hz | DEEP | Comunicación |
| `STATE_MARKET_MODE` | 888Hz | 10Hz | FLOW | Abundancia |
| `STATE_DEEP_FOCUS` | 40Hz | 14Hz | FOCUS | Concentración |

---

# 6. GENERACIÓN DE AUDIO

## 6.1 Script de Generación Elite

**Archivo:** `generate_elite_pineal.py`

### Estructura del Script de Hipnosis (30 min)

```
INTRO (0-3 min) - Beta state, grounding
├── Bienvenida
├── Instrucciones de posición
└── Respiración inicial

DESCENT (3-8 min) - Beta→Alpha
├── Visualización de luz
└── Relajación progresiva

DEEPENING (8-15 min) - Alpha→Theta
├── Activación pineal
├── Frecuencia 963Hz
└── Tercer ojo

PHI CLIMAX (15-20 min) - Deep Theta ★ PEAK at 18:32
├── Punto más profundo
├── Conexión cósmica
└── Transformación celular

INTEGRATION (20-27 min) - Theta→Alpha
├── Distribución de energía
├── Activación ADN
└── Integración

EMERGENCE (27-30 min) - Alpha→Beta
├── Regreso gradual
├── Grounding
└── Cierre
```

## 6.2 Elementos Mejorados (Elite Session)

```python
# 1. ISOCHRONIC PULSES
isochronic_freq = 7.83  # Hz
carrier = 200  # Hz (o 40Hz para "felt")

# 2. SCHUMANN RESONANCE
schumann = sin(2π × 7.83 × t) × 0.02

# 3. BRAINWAVE GRADIENT
# First third:  14Hz → 10Hz (Beta→Alpha)
# Middle third: 10Hz → 7.83Hz (Alpha→Theta)
# Final third:  7.83Hz → 10Hz (Theta→Alpha)

# 4. PHI POINT BOOST at 61.8% duration
phi_time = duration × 0.618
sigma = 60.0  # seconds
phi_boost = 1.0 + 0.2 × exp(-0.5 × ((t - phi_time) / sigma)²)

# 5. SUBLIMINAL 963Hz at -50dB
carrier_l = sin(2π × 959.1 × t) × 0.003
carrier_r = sin(2π × 966.9 × t) × 0.003

# 6. SIDECHAIN DUCKING
# Reduce music when voice active
ducking = 1.0 - (envelope × 0.35)
```

## 6.3 Pipeline de Renderizado

```
1. Generate Voice (ElevenLabs) with Time-Stretch
2. Apply Voice EQ (HPF 80Hz, Presence 2kHz, LPF 6kHz)
3. Generate Frequency Layers
4. Apply Phi Point Boost
5. Apply Sidechain Ducking
6. Final Mix (Voice 0.9 + Music 1.0)
7. Normalize to -1dB peak
8. Export as 24-bit PCM WAV @ 48kHz
```

---

# 7. SISTEMA DE ANÁLISIS

## 7.1 Métricas Evaluadas

| Métrica | Ideal | Cómo se mide |
|---------|-------|--------------|
| **Duration** | Exacto al target | `len(audio) / sample_rate` |
| **Phi Ratio** | 0.618 | `climax_time / duration` |
| **Dynamic Range** | 30-60 dB | `max_RMS - min_RMS` |
| **Voice Balance** | 10-30% silence | Voice activity detection |
| **Spectral Centroid** | 300-600Hz | Weighted frequency average |
| **Dominant Frequencies** | Target frequencies | FFT peak detection |

## 7.2 Scores y Verdicts

```python
# Duration Score
if error < 1.0s: score = 100 (PERFECT)
elif error < 10.0s: score = 75 (GOOD)
else: score = 50 (ACCEPTABLE)

# Phi Ratio Score
if compliant: score = 100 (OPTIMAL)
else: score = max(0, 100 - (error × 100))

# Dynamic Range Score
if range > 30dB: score = 100 (OPTIMAL)
elif range > 20dB: score = 75 (GOOD)
else: score = 50 (ACCEPTABLE)

# Overall Score
overall = mean([duration, phi, voice_balance, dynamic_range])

# Verdicts
if overall >= 90: "PERFECT"
elif overall >= 80: "OPTIMAL"
elif overall >= 65: "GOOD"
elif overall >= 50: "ACCEPTABLE"
else: "NEEDS_IMPROVEMENT"
```

---

# 8. CONFIGURACIÓN DE AUDIO ÓPTIMA

## 8.1 Configuración Final Aprobada

Después de múltiples iteraciones con feedback del usuario:

```python
CONFIGURACIÓN_ÓPTIMA = {
    "voice": {
        "provider": "ElevenLabs",
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam
        "name": "Adam (Spanish Native)",
        "processing": "NO time-stretch, NO pitch-shift",
        "eq": {
            "hpf": 80,  # Hz
            "lpf": 6000,  # Hz
            "presence_boost": 2000  # Hz, +2dB
        }
    },
    "frequencies": {
        "963Hz_carrier": {
            "level": -50,  # dB (SUBLIMINAL - inaudible)
            "beat": 7.83  # Hz (Schumann)
        },
        "sub_bass": {
            "frequency": 40,  # Hz
            "level": -28  # dB (felt, not heard)
        },
        "isochronic": {
            "carrier": 40,  # Hz (felt)
            "frequency": 7.83  # Hz pulse
        }
    },
    "music": {
        "type": "ethereal_harp",  # or "continuous_pad"
        "notes": "C5 pentatonic",
        "note_duration": 4.5,  # seconds
        "level": -20  # dB
    },
    "drone": {
        "enabled": False  # User found it annoying
    },
    "processing": {
        "sidechain_ducking": -35,  # % reduction when voice active
        "phi_point_boost": 20,  # % at 61.8%
        "dynamic_contour": True
    }
}
```

## 8.2 Problemas Encontrados y Soluciones

| Problema | Causa | Solución |
|----------|-------|----------|
| Zumbido molesto | 963Hz audible | Bajar a -50dB (subliminal) |
| Voz robótica | Pitch-shift -2 semitonos | Eliminar pitch-shift, voz natural |
| Drone molesto | 110Hz "BOOOOO" constante | Eliminar drone completamente |
| Piano cortado | Notas de 0.8s | Notas más largas (4-5s) o pad continuo |
| Voz extranjera | Liam voice (inglés) | Cambiar a Adam (español nativo) |

---

# 9. FRECUENCIAS Y SU PROPÓSITO

## 9.1 Frecuencias Solfeggio

| Frecuencia | Nombre | Propósito |
|------------|--------|-----------|
| 174 Hz | Foundation | Alivio del dolor |
| 285 Hz | Quantum | Sanación de tejidos |
| 396 Hz | Liberation | Liberar miedo/culpa |
| 417 Hz | Transformation | Facilitar cambio |
| **528 Hz** | **Miracle/DNA** | **Reparación ADN, sanación** |
| **639 Hz** | **Connection** | **Relaciones, telepatía** |
| 741 Hz | Awakening | Expresión, intuición |
| 852 Hz | Intuition | Despertar espiritual |
| **963 Hz** | **Divine/Pineal** | **Activación glándula pineal** |

## 9.2 Ondas Cerebrales (Brainwaves)

| Onda | Rango | Estado Mental | Uso |
|------|-------|---------------|-----|
| **Delta** | 0.5-4 Hz | Sueño profundo | Recuperación |
| **Theta** | 4-8 Hz | Meditación, REM | ✅ Hipnosis profunda |
| **Alpha** | 8-14 Hz | Relajación alerta | Creatividad |
| **Beta** | 14-30 Hz | Alerta activo | Concentración |
| **Gamma** | 30-100 Hz | Alta cognición | Aprendizaje |

## 9.3 Frecuencia Schumann

```
7.83 Hz - Resonancia fundamental de la Tierra
```

**Importancia:** El cerebro humano evolucionó sincronizado con esta frecuencia.
Su uso en sesiones de hipnosis facilita estados de relajación profunda.

## 9.4 Cómo se Implementan

### Binaural Beat (requiere auriculares)
```python
# El beat se percibe como la DIFERENCIA entre los dos oídos
left_ear = sin(2π × (963 - 3.915) × t)  # 959.085 Hz
right_ear = sin(2π × (963 + 3.915) × t)  # 966.915 Hz
# El cerebro percibe: 966.915 - 959.085 = 7.83 Hz
```

### Isochronic Tone (funciona sin auriculares)
```python
# Pulso ON/OFF a la frecuencia deseada
pulse = sin(2π × 7.83 × t) > 0  # Square wave
isochronic = carrier × pulse
```

---

# 10. APIs Y DEPENDENCIAS

## 10.1 ElevenLabs API

**Documentación:** https://elevenlabs.io/docs/api-reference

```python
# Request
POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}
Headers:
    xi-api-key: {API_KEY}
    Content-Type: application/json
Body:
    {
        "text": "...",
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {...}
    }

# Response: audio/mpeg stream
```

**Variable de entorno requerida:** `ELEVEN_API_KEY`

## 10.2 Dependencias Python (requirements.txt)

```
numpy>=1.24.0           # Procesamiento numérico
scipy>=1.10.0           # DSP, filtros
librosa>=0.10.0         # Audio analysis, time-stretch
soundfile>=0.12.0       # I/O de audio WAV
pydantic>=2.0.0         # Validación de datos
fastapi>=0.100.0        # API web
uvicorn>=0.22.0         # ASGI server
python-dotenv>=1.0.0    # Variables de entorno
torch>=2.0.0            # TTS local (opcional)
requests>=2.31.0        # HTTP client
```

## 10.3 Requisitos del Sistema

- Python 3.10+
- 8GB RAM mínimo (16GB recomendado para sesiones de 30 min)
- Auriculares de calidad (para efecto binaural completo)
- Conexión a internet (para ElevenLabs API)

---

# 11. RECOMENDACIONES DE MEJORA

## 11.1 Mejoras Técnicas Sugeridas

1. **Algoritmo de Phi Point mejorado**
   - Actualmente: Boost gaussiano en 61.8%
   - Mejora: Analizar estructura del script para colocar climax naturalmente

2. **Detección de pausas real**
   - Actualmente: ElevenLabs rellena pausas con silencio grabado
   - Mejora: Detectar y reemplazar con silencio digital puro

3. **Adaptive Ducking**
   - Actualmente: Ducking fijo
   - Mejora: Ducking proporcional a la intensidad de voz

4. **Gradient binaural más suave**
   - Actualmente: Transición lineal
   - Mejora: Curva S (ease-in-out) para transiciones más naturales

## 11.2 Mejoras de Contenido

1. **Scripts más largos por sección**
   - Actualmente: 6 secciones
   - Mejora: 10-12 secciones con mayor granularidad

2. **Variedad de voces**
   - Actualmente: Solo Adam
   - Mejora: Opciones masculina/femenina

3. **Personalización dinámica**
   - Actualmente: `{user_name}` hardcoded
   - Mejora: Variables para lugar, objetivo, etc.

## 11.3 Mejoras de Experiencia

1. **Presets por objetivo**
   - "Sueño profundo"
   - "Creatividad"
   - "Sanación"
   - "Manifestación"

2. **App móvil**
   - Offline playback
   - Tracking de sesiones
   - Biofeedback integration

3. **Hardware integration**
   - HRV monitoring
   - EEG feedback (Muse, etc.)

---

# APÉNDICE A: CÓDIGO DE GENERADOR ELITE

```python
# Fragmento clave de generate_elite_pineal.py

# 1. ISOCHRONIC PULSES (7.83Hz)
isochronic_envelope = 0.5 + 0.5 * signal.square(2 * np.pi * 7.83 * t)
isochronic = np.sin(2 * np.pi * 200 * t) * 0.03 * isochronic_envelope

# 2. SCHUMANN RESONANCE
schumann = np.sin(2 * np.pi * 7.83 * t) * 0.02

# 3. BRAINWAVE GRADIENT
third = int(len(t) / 3)
freq_curve = np.zeros(len(t))
freq_curve[:third] = np.linspace(14, 10, third)
freq_curve[third:2*third] = np.linspace(10, 7.83, third)
freq_curve[2*third:] = np.linspace(7.83, 10, len(t) - 2*third)

# 4. PHI POINT BOOST
phi_time = DURATION * 0.618
sigma = 60.0
phi_boost = 1.0 + 0.2 * np.exp(-0.5 * ((t - phi_time) / sigma) ** 2)

# 5. SUBLIMINAL 963Hz
carrier_963_l = np.sin(2 * np.pi * 959.1 * t) * 0.003
carrier_963_r = np.sin(2 * np.pi * 966.9 * t) * 0.003
```

---

# APÉNDICE B: ARCHIVOS DE AUDIO GENERADOS

| Archivo | Duración | Configuración |
|---------|----------|---------------|
| `elite_pineal_30min_20260205_222243.wav` | 30 min | ✅ Configuración final Elite |
| `preview_final_20260205_220048.wav` | 18s | Adam natural + arpa |
| `preview_perfected_1min_20260205_223047.wav` | 1 min | Isochronic 40Hz + pad |

---

# APÉNDICE C: SESIÓN DE PRUEBAS

## Previews generados durante desarrollo:

1. `preview_comfort_*` - GENOME_COMFORT, ruido rosa (descartado: ruidoso)
2. `preview_pure_*` - GENOME_PURE (descartado: 963Hz molesto)
3. `preview_subliminal_*` - 963Hz a -30dB (descartado: aún audible)
4. `preview_piano_*` - Piano pentatónico (descartado: notas cortadas)
5. `preview_tibetan_*` - Cuencos tibetanos (descartado: no gustó)
6. `preview_harp_*` - Arpa etérea ✅
7. `preview_melodic_drone_*` - Con drone 110Hz (descartado: molesto)
8. `preview_harp_clean_*` - Sin drone ✅
9. `preview_deep_hypnosis_*` - Voz lenta/profunda (descartado: robótica)
10. `preview_natural_slow_*` - Time-stretch (descartado: robótica)
11. `preview_final_*` - Adam natural ✅

---

**FIN DEL INFORME**

*Generado por Reality Engine v5.0 - Sistema de Hipnosis con Inyección de Frecuencias*
