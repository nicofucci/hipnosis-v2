# Voice Engine v2

> **ElevenLabs no hipnotiza. ElevenLabs solo pronuncia.**  
> El trance lo crea este motor con: timing, endings abiertos, doble capa, respiración subliminal y mastering oscuro.

## Instalación

El módulo usa las dependencias existentes del proyecto. No requiere instalación adicional.

## Uso Rápido

```python
from src.voice_engine_v2.main import generate_hypnotic_voice

result = generate_hypnotic_voice(
    voice_id="TxGEqnHWrfWFTfGW9XjX",
    text_hypno="""
Y ahora... [p=0.6] no hace falta entender... ⤵ [p=1.1]
solo permitir... ⟂ calma... [p=0.8]
""",
    preset="deep_trance_v1",
    seed=1337,
    output_dir="./output"
)

print(result["voice_final"])  # ./output/voice_final.wav
```

## Sintaxis HypnoScript

| Marca | Significado | Ejemplo |
|-------|-------------|---------|
| `...` | Micro pausa (0.12-0.22s) | `Y ahora... respira...` |
| `[p=0.8]` | Pausa exacta (segundos) | `[p=0.8]` |
| `⤵` | Final abierto (fade) | `solo permitir... ⤵` |
| `⟂` | Pausa antes de palabra | `⟂ calma...` |

## Presets

- **deep_trance_v1**: Pausas largas, capa sub profunda (-24dB, -2st, +6% stretch)
- **focus_alpha_v1**: Pausas cortas, capa sub sutil (-20dB, -1st, +3% stretch)

## Salidas

- `voice_main.wav` - Voz principal procesada
- `voice_sub.wav` - Capa subconsciente
- `breath_layer.wav` - Respiración subliminal
- `voice_final.wav` - **Mezcla masterizada final**
- `debug_timeline.json` - Metadatos de timing

## Testing

```bash
# Test de integración
python -m src.voice_engine_v2.quick_test_runner --mode integration

# Test A/B
python -m src.voice_engine_v2.quick_test_runner --mode ab_test

# Test del compilador
python -m src.voice_engine_v2.quick_test_runner --mode compiler
```

## Criterio de Éxito

- ✅ "me fui y no sé cuándo" = **ÉXITO**
- ❌ "qué linda voz" = **FALLO**
