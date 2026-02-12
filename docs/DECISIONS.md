# 🧠 REALITY ENGINE — REGISTRO DE DECISIONES ARQUITECTÓNICAS (ADB)

Este documento registra las decisiones técnicas y de diseño críticas, el contexto, las alternativas consideradas y la conclusión.

---

## [ADR-001] ARQUITECTURA "LOCAL-FIRST" ABSOLUTA
**Fecha:** 2026-01-26
**Estado:** Aprobado

### Contexto
Reality Engine maneja datos extremadamente sensibles: miedos, traumas, deseos y patrones subconscientes del usuario. Además, se requiere latencia baja y disponibilidad total (incluso sin internet) para no interrumpir el "ritual".

### Decisión
El sistema correrá 100% en local. No habrá envío de datos a nubes externas para procesamiento (ni para TTS, ni para LLM).

### Consecuencias
*   **A favor:** Privacidad total (GDPR/Ethics compliant), funciona offline, cero coste recurrente de APIs.
*   **En contra:** Requiere hardware más potente en el lado del cliente (GPU/CPU/RAM). La calidad de los modelos locales (8B) es inferior a los masivos (GPT-4), pero suficiente para hipnosis si se hace fine-tuning.

---

## [ADR-002] PYTHON COMO LENGUAJE "BACKEND" NATIVO
**Fecha:** 2026-01-26
**Estado:** Aprobado

### Contexto
Necesitamos integrar librerías de IA (PyTorch, Transformers) y procesamiento de audio avanzado (Librosa, Scipy).

### Decisión
Utilizar Python como el núcleo lógico y de procesamiento, expuesto vía FastAPI para la interfaz de usuario.

### Alternativas
*   *Node.js:* Bueno para IO, pero deficiente para cálculo matemático pesado (audio DSP) e integración de IA nativa.
*   *Rust:* Excelente performance, pero ecosistema de IA/Audio más inmaduro o complejo de prototipar rápido.

---

## [ADR-003] TAURI/ELECTRON PARA LA INTERFAZ
**Fecha:** 2026-01-26
**Estado:** Propuesta (Preferencia por Tauri)

### Contexto
Necesitamos una UI rica, moderna y animada (Web Tech) pero que controle procesos locales del sistema.

### Decisión
Usar tecnología web empaquetada como app de escritorio.
**Preferencia:** Tauri (Rust) sobre Electron.
*   **Motivo:** Tauri consume drásticamente menos RAM que Electron. Dado que correremos modelos de IA locales que consumen mucha memoria, ahorrar ~500MB en la UI es crítico.

---

## [ADR-004] GENERACIÓN DE AUDIO HÍBRIDA (SÍNTESIS + MUESTRAS)
**Fecha:** 2026-01-26
**Estado:** Aprobado

### Contexto
Generar todo el audio (música, efectos, voz) sintéticamente es costoso computacionalmente en tiempo real.

### Decisión
*   **Frecuencias (Binaural):** Generación matemática en tiempo real (Senoide pura).
*   **Ambientes/Música:** Loops y stems pre-renderizados de alta calidad mezclados dinámicamente.
*   **Voz:** Síntesis TTS en tiempo lógico (pre-búfer o pre-render antes de iniciar).

---

## [ADR-005] RENDERING PRE-SESIÓN (NO STREAMING GENERATIVO)
**Fecha:** 2026-01-26
**Estado:** Aprobado (Hardening)

### Contexto
El "Streaming en tiempo real" de audio generado por IA presenta riesgos de cortes, latencia inesperada o fallos de generación en medio de un estado de trance, lo cual podría ser traumático o disruptivo.

### Decisión
La sesión se generará por completo (renderizado a WAV) **antes** de comenzar la reproducción.

### Consecuencias
*   **Seguridad:** Garantiza una reproducción fluida y sin errores una vez iniciada.
*   **Calidad:** Permite mastering y normalización precisa de todo el bloque de audio.
*   **UX:** Introduce un tiempo de espera ("Cargando sesión...") al inicio. Esto se puede mitigar presentándolo como una "Preparación Ritual".

---

## [ADR-006] CIFRADO DE DATOS EN REPOSO (SQLCIPHER)
**Fecha:** 2026-01-26
**Estado:** Aprobado (Hardening)

### Contexto
La base de datos contiene perfiles psicológicos profundos. Si un tercero accede al archivo .db, la privacidad del usuario se viola catastróficamente.

### Decisión
Uso de SQLCipher (extensión de SQLite) con AES-256. Claves derivadas de contraseña de usuario, nunca almacenadas en texto plano en disco.

---

## [ADR-007] SAFETY ENGINE DETERMINISTA
**Fecha:** 2026-01-26
**Estado:** Aprobado (Hardening)

### Contexto
Los LLMs pueden alucinar o generar contenido inapropiado. En un contexto de alta sugestibilidad (hipnosis), esto es un riesgo clínico inaceptable.

### Decisión
Implementar una capa de validación basada en reglas (Regex, Whitelists) que bloqueen la generación si detectan patrones peligrosos, **antes** de synthesizar voz. El LLM no tiene la última palabra.

---

## [ADR-008] ESTÁNDAR 48kHz END-TO-END
**Fecha:** 2026-01-26
**Estado:** FINAL (v1.1.1)

### Contexto
La mezcla de tasas de muestreo (44.1 vs 48kHz) genera artefactos de aliasing y carga innecesaria de CPU en re-sampling, afectando la pureza de las frecuencias binaurales.

### Decisión
Forzar 48kHz en todo el pipeline (Síntesis, Mezcla, Entrega).
*   **Motivo:** 48kHz es el estándar de video/audio digital moderno y ofrece mayor margen para filtros (anti-aliasing) que 44.1kHz.

## [ADR-009] PARAMETER GATING EN SAFETY LAYER
**Fecha:** 2026-01-26
**Estado:** FINAL (v1.1.1)

### Contexto
La seguridad no es solo evitar "palabras malas". Un usuario ansioso no debe ser inducido demasiado rápido.

### Decisión
El Safety Engine modificará activamente los parámetros de la sesión (duración, intensidad, tipo de ondas) basándose en flags clínicos del perfil.

## [ADR-010] FORMATO DE EXPORTACIÓN .REALITY
**Fecha:** 2026-01-26
**Estado:** FINAL (v1.1.1)

### Contexto
Necesidad de portabilidad sin sacrificar seguridad.

### Decisión
Crear un formato contenedor propietario (ZIP cifrado) `.reality` para snapshots de perfil y sesiones. La clave de cifrado se gestiona aparte.
