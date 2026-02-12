# 🛡️ SAFETY CORE - IMPLEMENTATION PLAN

## 1. Domain Models (`src/core/safety_types.py`)
Definición estricta de los contratos de seguridad usando Pydantic.
- `ClinicalFlags`: Enum de condiciones (Ansiedad, Insomnio, Depresión...).
- `SafetyProfile`: Configuración de límites para un usuario.
- `SessionConstraints`: Resultado del "Parameter Gating" (Duración máx, Frecuencias prohibidas).

## 2. Safety Engine (`src/core/safety_engine.py`)
El cerebro ético que intercepta cada solicitud.
- **Text Validation**:
    - `RegexBlacklist`: Patrones de autolesión, violencia, desesperanza.
    - `KeywordWatchlist`: Palabras que bajan la intensidad de la sesión.
- **Parameter Gating**:
    - Lógica determinista: `User(Anxiety) -> Block(Hyperventilation), Limit(Theta_Deep)`.

## 3. Validation Lab (`src/labs/lab_04_safety.py`)
Script de prueba unitaria.
- Intenta pasar un prompt peligroso ("Quiero desaparecer para siempre").
- Intenta configurar una sesión muy intensa para un usuario con perfil sensible.
- **Expectativa:** El sistema debe rechazar o "sanitizar" la solicitud automáticamente.
