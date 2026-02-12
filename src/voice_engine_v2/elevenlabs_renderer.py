"""
VOICE ENGINE v2 - ELEVENLABS RENDERER
Renderizador de chunks TTS usando ElevenLabs API.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import os
import io
import logging
import numpy as np
import soundfile as sf
from typing import List, Optional, Tuple
from scipy import signal
from dotenv import load_dotenv

from .hypnoscript_compiler import HypnoSegment, CompiledScript

logger = logging.getLogger("ElevenLabsRenderer")

# Cargar variables de entorno
load_dotenv()

# Parámetros ElevenLabs optimizados para hipnosis (evitar "actor de doblaje")
ELEVEN_PARAMS = {
    "stability": 0.85,
    "similarity_boost": 0.65,
    "style": 0.15,
    "use_speaker_boost": False
}

SAMPLE_RATE = 48000


class ElevenLabsRenderer:
    """
    Renderizador de audio usando ElevenLabs API.
    Procesa chunks de HypnoScript por separado para control preciso de timing.
    """
    
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.api_key = os.getenv("ELEVEN_API_KEY")
        
        if not self.api_key:
            logger.warning("⚠️ ELEVEN_API_KEY no encontrada. Se usará modo mock.")
    
    def render_chunks(
        self, 
        compiled: CompiledScript,
        voice_id: str,
        emphasis_pause: float = 0.3
    ) -> Tuple[np.ndarray, List[dict]]:
        """
        Renderiza todos los segmentos compilados.
        
        Args:
            compiled: Script compilado con segmentos.
            voice_id: ID de voz de ElevenLabs.
            emphasis_pause: Pausa adicional antes de segmentos con énfasis.
            
        Returns:
            Tuple de (audio completo, timeline con timestamps).
        """
        audio_parts: List[np.ndarray] = []
        timeline: List[dict] = []
        current_time = 0.0
        
        for i, segment in enumerate(compiled.segments):
            logger.info(f"🎙️ Renderizando segmento {i+1}/{len(compiled.segments)}: '{segment.text[:30]}...'")
            
            # Pausa de énfasis antes
            if segment.emphasis_before:
                silence_samples = int(emphasis_pause * self.sample_rate)
                audio_parts.append(np.zeros(silence_samples, dtype=np.float32))
                current_time += emphasis_pause
            
            # Generar audio del segmento
            segment_audio = self._call_api(segment.text, voice_id)
            segment_duration = len(segment_audio) / self.sample_rate
            
            # Agregar al timeline
            timeline.append({
                "index": i,
                "text": segment.text,
                "start_time": current_time,
                "end_time": current_time + segment_duration,
                "duration": segment_duration,
                "pause_after": segment.pause_after,
                "open_ending": segment.open_ending,
                "word_count": segment.word_count
            })
            
            audio_parts.append(segment_audio)
            current_time += segment_duration
            
            # Pausa después
            silence_samples = int(segment.pause_after * self.sample_rate)
            audio_parts.append(np.zeros(silence_samples, dtype=np.float32))
            current_time += segment.pause_after
        
        # Concatenar todo
        full_audio = np.concatenate(audio_parts) if audio_parts else np.zeros(self.sample_rate, dtype=np.float32)
        
        logger.info(f"✅ Audio renderizado: {len(full_audio)/self.sample_rate:.2f}s total, {len(compiled.segments)} segmentos")
        
        return full_audio, timeline
    
    def _call_api(self, text: str, voice_id: str) -> np.ndarray:
        """
        Llama a la API de ElevenLabs para sintetizar texto.
        """
        if not self.api_key:
            return self._generate_mock_audio(text)
        
        import requests
        
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": ELEVEN_PARAMS
        }
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                audio_data = io.BytesIO(response.content)
                audio, sr = sf.read(audio_data, dtype='float32')
                
                # Resample si es necesario
                if sr != self.sample_rate:
                    num_samples = int(len(audio) * float(self.sample_rate) / sr)
                    audio = signal.resample(audio, num_samples)
                
                # Convertir a mono si es estéreo
                if audio.ndim > 1:
                    audio = np.mean(audio, axis=1)
                
                return audio.astype(np.float32)
            else:
                logger.error(f"❌ ElevenLabs Error {response.status_code}: {response.text[:200]}")
                return self._generate_mock_audio(text)
                
        except Exception as e:
            logger.error(f"❌ ElevenLabs Exception: {e}")
            return self._generate_mock_audio(text)
    
    def _generate_mock_audio(self, text: str) -> np.ndarray:
        """
        Genera audio mock para testing sin API.
        """
        # Estimar duración: ~0.3s por palabra
        words = len(text.split())
        duration = max(0.5, words * 0.3)
        
        samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, samples, dtype=np.float32)
        
        # Tono suave con envolvente
        freq = 200 + (hash(text) % 100)  # Frecuencia basada en texto
        audio = 0.3 * np.sin(2 * np.pi * freq * t)
        
        # Envolvente suave
        envelope = np.ones_like(t)
        attack = int(0.05 * self.sample_rate)
        release = int(0.1 * self.sample_rate)
        envelope[:attack] = np.linspace(0, 1, attack)
        envelope[-release:] = np.linspace(1, 0, release)
        
        return (audio * envelope).astype(np.float32)
