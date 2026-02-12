"""
VOICE ENGINE v2 - HYPNOSCRIPT COMPILER
Parser de texto HypnoScript con marcas de timing y efectos.

Sintaxis soportada:
- "..." = micro pausa natural (0.12–0.22s)
- "[p=0.8]" = pausa exacta en segundos
- "⤵" = final abierto (aplicar micro fade + oscurecer)
- "⟂" = pausa ANTES de palabra clave

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import re
import random
import logging
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

logger = logging.getLogger("HypnoScriptCompiler")


@dataclass
class HypnoSegment:
    """Segmento procesable de HypnoScript."""
    text: str                    # Texto limpio para TTS
    pause_after: float           # Pausa en segundos después del segmento
    open_ending: bool = False    # Aplicar micro fade al final
    emphasis_before: bool = False  # Pausa antes de este segmento
    word_count: int = 0          # Número de palabras


@dataclass
class CompiledScript:
    """Resultado de compilación de HypnoScript."""
    segments: List[HypnoSegment]
    pacing_map: dict = field(default_factory=dict)
    total_estimated_duration: float = 0.0


class HypnoScriptCompiler:
    """
    Compilador de HypnoScript.
    Convierte texto con marcas a segmentos procesables para TTS.
    """
    
    # Regex patterns
    MICRO_PAUSE = re.compile(r'\.{3}')  # ...
    EXACT_PAUSE = re.compile(r'\[p=(\d+\.?\d*)\]')  # [p=0.8]
    OPEN_ENDING = re.compile(r'⤵')  # Unicode arrow
    EMPHASIS_BEFORE = re.compile(r'⟂')  # Unicode perpendicular
    
    # Alternativas ASCII para compatibilidad
    OPEN_ENDING_ALT = re.compile(r'\[open\]|\[fade\]')
    EMPHASIS_BEFORE_ALT = re.compile(r'\[em\]|\[emphasis\]')
    
    def __init__(self, seed: int = 1337):
        """
        Args:
            seed: Semilla para pausas aleatorias reproducibles.
        """
        self.seed = seed
        self.rng = random.Random(seed)
        
    def _get_micro_pause(self) -> float:
        """Genera una micro pausa natural (0.12-0.22s)."""
        return self.rng.uniform(0.12, 0.22)
    
    def _clean_text_for_tts(self, text: str) -> str:
        """Limpia el texto de marcas para enviar a TTS."""
        # Remover todas las marcas
        cleaned = text
        cleaned = self.MICRO_PAUSE.sub('', cleaned)
        cleaned = self.EXACT_PAUSE.sub('', cleaned)
        cleaned = self.OPEN_ENDING.sub('', cleaned)
        cleaned = self.OPEN_ENDING_ALT.sub('', cleaned)
        cleaned = self.EMPHASIS_BEFORE.sub('', cleaned)
        cleaned = self.EMPHASIS_BEFORE_ALT.sub('', cleaned)
        
        # Normalizar espacios
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned
    
    def _chunk_text(self, text: str, min_words: int = 6, max_words: int = 12) -> List[str]:
        """
        Divide texto en chunks de 6-12 palabras respetando puntuación.
        """
        words = text.split()
        
        if len(words) <= max_words:
            return [text] if text.strip() else []
        
        chunks = []
        current_chunk = []
        
        for word in words:
            current_chunk.append(word)
            
            # Verificar si debemos cerrar el chunk
            word_ends_sentence = word.rstrip().endswith(('.', '?', '!', ',', ';', ':'))
            chunk_len = len(current_chunk)
            
            should_break = (
                (chunk_len >= min_words and word_ends_sentence) or
                chunk_len >= max_words
            )
            
            if should_break:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
        
        # Agregar resto
        if current_chunk:
            if chunks and len(current_chunk) < min_words // 2:
                # Unir con el último chunk si es muy corto
                chunks[-1] += ' ' + ' '.join(current_chunk)
            else:
                chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def compile(self, hypno_text: str, pause_range: Tuple[float, float] = (0.45, 1.25)) -> CompiledScript:
        """
        Compila un texto HypnoScript a segmentos procesables.
        
        Args:
            hypno_text: Texto con marcas HypnoScript.
            pause_range: Rango de pausas irregulares (min, max) en segundos.
            
        Returns:
            CompiledScript con segmentos y metadata.
        """
        segments: List[HypnoSegment] = []
        pacing_map = {
            "micro_pauses": 0,
            "exact_pauses": [],
            "open_endings": 0,
            "emphasis_points": 0,
            "total_segments": 0
        }
        
        # Reset RNG para reproducibilidad
        self.rng = random.Random(self.seed)
        
        # Dividir por líneas primero (cada línea es una "frase lógica")
        lines = hypno_text.strip().split('\n')
        
        for line in lines:
            if not line.strip():
                continue
            
            # Procesar cada línea
            self._process_line(line, segments, pacing_map, pause_range)
        
        # Calcular duración estimada
        total_duration = sum(
            seg.pause_after + (len(seg.text.split()) * 0.3)  # ~0.3s por palabra
            for seg in segments
        )
        
        pacing_map["total_segments"] = len(segments)
        
        return CompiledScript(
            segments=segments,
            pacing_map=pacing_map,
            total_estimated_duration=total_duration
        )
    
    def _process_line(
        self, 
        line: str, 
        segments: List[HypnoSegment],
        pacing_map: dict,
        pause_range: Tuple[float, float]
    ):
        """Procesa una línea de HypnoScript."""
        
        # 1. Detectar marcas globales de línea (Ending/Emphasis)
        has_open_ending = bool(self.OPEN_ENDING.search(line) or self.OPEN_ENDING_ALT.search(line))
        # Emphasis ahora se maneja por token si quiero ser preciso, pero mantenemos simple por ahora
        
        if has_open_ending:
            pacing_map["open_endings"] += 1

        # 2. Dividir la línea por tokens de PAUSA EXACTA y MICRO PAUSAS
        # Regex captura el delimitador para mantenerlo: split(r'(\[p=.*?\]|\.{3})')
        parts = re.split(r'(\[p=\d+\.?\d*\]|\.{3})', line)
        
        # parts será algo como: ['Hola ', '[p=2.0]', ' amigo ', '...', ' bien']
        
        current_text_buffer = ""
        
        for i, part in enumerate(parts):
            # Caso A: Es una pausa exacta [p=N]
            if self.EXACT_PAUSE.match(part):
                # Extraer valor
                val_str = re.search(r'\d+\.?\d*', part).group()
                pause_val = float(val_str)
                pacing_map["exact_pauses"].append(pause_val)
                self._apply_pause(pause_val, current_text_buffer, segments, pause_range)
                current_text_buffer = ""
            
            # Caso B: Es una micro pausa "..."
            elif self.MICRO_PAUSE.match(part):
                pacing_map["micro_pauses"] += 1
                pause_val = 0.2 # Valor fijo para micro pausa estricta solicitada
                self._apply_pause(pause_val, current_text_buffer, segments, pause_range)
                current_text_buffer = ""

            # Caso C: Es texto (o otras marcas que se limpian después)
            else:
                current_text_buffer += part
                
        # 3. Procesar el buffer final (si quedó texto después de la última pausa)
        if current_text_buffer.strip():
            # La pausa final de la línea es aleatoria (o derivada del rango)
            # EXCEPTO si hubo open ending
            self._create_segments_from_text(
                current_text_buffer, 
                segments, 
                final_pause=None, # None indica "usar random del rango"
                pause_range=pause_range,
                is_line_end=True,
                force_open_ending=has_open_ending
            )
            
    def _apply_pause(
        self, 
        pause_val: float, 
        current_text_buffer: str, 
        segments: List[HypnoSegment],
        pause_range: Tuple[float, float]
    ):
        """Aplica una pausa al segmento anterior o actual."""
        # Si tenemos texto acumulado, lo procesamos y le asignamos ESTA pausa
        if current_text_buffer.strip():
            self._create_segments_from_text(
                current_text_buffer, 
                segments, 
                final_pause=pause_val, 
                pause_range=pause_range,
                is_line_end=False
            )
        else:
            # Si no hay texto antes (ej: "[p=2] Hola"), agregamos la pausa al segmento ANTERIOR si existe
            if segments:
                segments[-1].pause_after += pause_val
            else:
                # Si es el inicio absoluto, es un delay inicial. 
                # Podríamos crear un segmento vacío o ignorarlo.
                pass

    def _create_segments_from_text(
        self,
        text: str,
        segments: List[HypnoSegment],
        final_pause: Optional[float],
        pause_range: Tuple[float, float],
        is_line_end: bool,
        force_open_ending: bool = False
    ):
        """Ayudante para chunkear texto y asignar pausas."""
        
        # Limpiar texto
        clean_text = self._clean_text_for_tts(text)
        if not clean_text:
            return

        # Dividir en chunks
        chunks = self._chunk_text(clean_text)
        
        for i, chunk in enumerate(chunks):
            is_last_chunk = (i == len(chunks) - 1)
            
            # Determinación de Pausa
            if is_last_chunk:
                if final_pause is not None:
                    # Pausa explicita
                    pause_after = final_pause
                else:
                    # Pausa final de línea (random)
                    pause_after = self.rng.uniform(*pause_range)
            else:
                # Pausa entre chunks de un mismo bloque
                pause_after = self.rng.uniform(0.15, 0.35)
            
            # Variación natural (menor para pausas exactas)
            if final_pause is None:
                pause_after += self.rng.uniform(-0.05, 0.05)
            
            pause_after = max(0.1, pause_after)
            
            # Detectar Emphasis (simplificado, si la marca estaba en este bloque)
            # (Mejorable: detectar ⟂ posición exacta)
            
            segment = HypnoSegment(
                text=chunk,
                pause_after=pause_after,
                open_ending=(force_open_ending and is_last_chunk),
                emphasis_before=False, # TODO: Implementar preciso
                word_count=len(chunk.split())
            )
            segments.append(segment)
