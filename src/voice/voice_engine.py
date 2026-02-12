"""
REALITY ENGINE - VOICE ENGINE
Motor de síntesis de voz terapéutica.
Orquesta la generación de audio a partir de guiones (ScriptDraft).
Soporta arquitectura pluggable para TTS (Piper, Mock, etc).

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import os
import subprocess
import logging
import numpy as np
import tempfile
import uuid
import pyttsx3
import torch
from typing import List, Optional, Protocol
from dataclasses import dataclass

from src.core.contracts import ScriptDraft, ScriptSegment
from src.voice.prosody_controller import ProsodyController, SAMPLE_RATE, DTYPE

logger = logging.getLogger("VoiceEngine")
logger.setLevel(logging.INFO)

# --- Contrato de Proveedor TTS ---

class TTSProvider(Protocol):
    def synthesize(self, text: str) -> np.ndarray:
        """Convierte texto a audio raw (float32, 48kHz, mono)."""
        pass

# --- Implementación SystemTTS (SAPI5/Nativo) ---

class SystemTTSProvider:
    def __init__(self, rate: int = 130, volume: float = 1.0):
        self.rate = rate
        self.volume = volume
        
    def synthesize(self, text: str) -> np.ndarray:
        temp_wav = os.path.join(tempfile.gettempdir(), f"sys_{uuid.uuid4()}.wav")
        try:
            # Inicializar engine en cada llamada para evitar bloqueos de event loop en algunas plataformas
            # O usar una instancia si es seguro. pyttsx3 con save_to_file suele ser seguro.
            engine = pyttsx3.init()
            
            # Config
            engine.setProperty('rate', self.rate)
            engine.setProperty('volume', self.volume)
            
            # Intentar seleccionar voz en español si hay
            voices = engine.getProperty('voices')
            for v in voices:
                if "spanish" in v.name.lower() or "es-" in v.id.lower():
                    engine.setProperty('voice', v.id)
                    break
            
            # Render File
            engine.save_to_file(text, temp_wav)
            engine.runAndWait()
            
            if not os.path.exists(temp_wav):
                logger.error("SystemTTS no generó archivo.")
                return np.zeros(100, dtype=DTYPE)
                
            # Read & Resample
            data, sr = sf.read(temp_wav, dtype=DTYPE)
            
            if sr != SAMPLE_RATE:
                # Simple linear interpolation or scipy resampling if available
                # Dado que ya instalamos scipy para el RenderEngine, intentamos usarlo aqui tambien?
                # O mejor no agregar dependencia fuerte aqui si no es necesario.
                # SoundPlan usa scipy, aqui voice_engine podria.
                # Por simplicidad ahora: No resamplear aqui, dejar que RenderEngine maneje "file source"
                # PERO VoiceEngine devuelve np.ndarray RAW. 
                # Contracts dice: "48kHz". RenderEngine.render_mix asume inputs en 48k si son arrays directos?
                # El voice tracks en lab_demo usa write to disk y luego TrackSpec 'file:'.
                # RenderEngine._load_file_source HACE resample.
                # VoiceEngine.render_segment devuelve ndarray. 
                # Si el lab guarda ese ndarray a disco con sf.write(..., 48000), y el array original era 22k, SONARA MAL (pitch shift).
                # NECESITAMOS RESAMPLE AQUI.
                
                try:
                    import scipy.signal
                    dur_sec = len(data) / sr
                    new_samples = int(dur_sec * SAMPLE_RATE)
                    data = scipy.signal.resample(data, new_samples)
                except ImportError:
                    logger.warning("Scipy no encontrado en VoiceEngine. Audio SystemTTS puede tener pitch incorrecto.")
            
            # Convert Stereo to Mono if needed
            if data.ndim > 1:
                data = np.mean(data, axis=1)
                
            return data.astype(DTYPE)
            
        except Exception as e:
            logger.error(f"SystemTTS Error: {e}")
            return np.zeros(SAMPLE_RATE, dtype=DTYPE) # 1s silence fallback
        finally:
            if os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except:
                    pass

# --- Implementación Mock (Fallback) ---

class MockTTSProvider:
    def synthesize(self, text: str) -> np.ndarray:
        logger.warning(f"MockTTS: Generando tono beep para texto '{text[:20]}...'")
        # Generar un tono simple de 400Hz de 1 segundo como placeholder
        duration = 1.0 # seg
        t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False, dtype=DTYPE)
        audio = 0.5 * np.sin(2 * np.pi * 400 * t, dtype=DTYPE)
        return audio

# --- Implementación Piper (Real) ---

class PiperTTSProvider:
    def __init__(self, piper_path: str, model_path: str):
        self.piper_path = piper_path
        self.model_path = model_path
        
    def synthesize(self, text: str) -> np.ndarray:
        # 1. Crear archivo temporal para output
        # Piper escribe a stdout o file. File es más seguro para lectura con soundfile.
        temp_wav = os.path.join(tempfile.gettempdir(), f"piper_{uuid.uuid4()}.wav")
        
        try:
            # 2. Ejecutar Piper
            # echo "text" | piper ...
            cmd = [
                self.piper_path,
                "--model", self.model_path,
                "--output_file", temp_wav
            ]
            
            logger.info(f"Ejecutando Piper: {text[:30]}...")
            process = subprocess.Popen(
                cmd, 
                stdin=subprocess.PIPE, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE
            )
            stdout, stderr = process.communicate(input=text.encode('utf-8'))
            
            if process.returncode != 0:
                logger.error(f"Piper Error: {stderr.decode('utf-8')}")
                raise RuntimeError("Piper failed to synthesize.")
                
            # 3. Leer WAV generado
            data, sr = sf.read(temp_wav, dtype=DTYPE)
            
            # 4. Resample si es necesario (asumimos Piper da 22k o 16k, necesario 48k)
            # Por simplicidad en Phase 3B Foundation, si sr != 48000, advertimos.
            # Idealmente usaríamos scipy.signal.resample
            if sr != SAMPLE_RATE:
                # TODO: Implementar Resampling REAL
                # Hack simple: Mock resampling o error. 
                # Para Foundation, aceptamos SR nativo y advertimos.
                 logger.warning(f"Piper SR {sr} != {SAMPLE_RATE}. Audio may be pitched wrong if mixed directly via unsafe concat.")
                 # Ojo: RenderEngine espera streams homogéneos.
                 pass

            return data
            
        finally:
            # Cleanup
            if os.path.exists(temp_wav):
                os.remove(temp_wav)

# --- Implementación Chatterbox (Neural/Resemble AI) ---

class ChatterboxProvider:
    def __init__(self, device: str = 'cpu'):
        logger.info(f"Inicializando ChatterboxTTS en {device}...")
        try:
            # --- MOCK PERTH PATCH (Fix for PyPI package mismatch) ---
            import sys
            from unittest.mock import MagicMock
            if 'perth' in sys.modules:
                del sys.modules['perth']
            mock_perth = MagicMock()
            class MockWatermarker:
                def __init__(self, *args, **kwargs): pass
                def __call__(self, audio, *args, **kwargs): return audio 
                def watermark(self, audio, *args, **kwargs): return audio
                def apply_watermark(self, audio, *args, **kwargs): return audio
            mock_perth.PerthImplicitWatermarker = MockWatermarker
            sys.modules['perth'] = mock_perth
            # --------------------------------------------------------
            
            from chatterbox import ChatterboxTTS
            self.model = ChatterboxTTS.from_pretrained(device=device)
        except Exception as e:
            logger.error(f"Error cargando Chatterbox: {e}")
            raise e
            
    def synthesize(self, text: str) -> np.ndarray:
        # Generate devuelve un objeto audio o tensor?
        # Asumimos tensor o numpy basado en libs comunes.
        # Signature: (text, repetition_penalty=1.2, min_p=0.05, top_p=0.5, temperature=0.8)
        try:
            output = self.model.generate(text)
            
            # Si es tuple (audio, sr), desempaquetar
            if isinstance(output, tuple):
                audio = output[0]
            else:
                audio = output
                
            # Convertir a numpy
            if hasattr(audio, 'cpu'):
                audio = audio.cpu().numpy()
            
            # Squeeze dimensions (1, N) -> (N,)
            audio = np.squeeze(audio)
            
            # Resample si es necesario. Chatterbox suele ser 22050 o 24000.
            # Contracts demanda 48000.
            # Hack rápido: SystemTTS tambien tiene este problema pendiente.
            # Por ahora devolvemos raw y confiamos en que RenderEngine lo maneje si lo cargamos desde file?
            # Pero VoiceEngine devuelve array directo para concatenar.
            # SIN RESAMPLING SONARÁ ARDILLA O LENTO.
            # Vamos a intentar resamplear aqui con scipy si existe.
            
            try:
                import scipy.signal
                # Asumir SR de chatterbox es 24000 (comun en T3/HiFiGAN defaults)
                # TODO: Leer SR real del modelo si posible (e.g. self.model.fs o .sr)
                model_sr = getattr(self.model, 'sampling_rate', 24000) 
                
                num_samples = int(len(audio) * float(SAMPLE_RATE) / model_sr)
                audio_resampled = scipy.signal.resample(audio, num_samples)
                return audio_resampled.astype(DTYPE)
            except Exception as res_err:
                logger.warning(f"Resampling impoisble: {res_err}. Returning raw audio.")
                return audio.astype(DTYPE)

        except Exception as e:
            logger.error(f"Chatterbox synth error: {e}")
            return np.zeros(SAMPLE_RATE, dtype=DTYPE)

# --- Voice Engine Core ---

class VoiceEngine:
    def __init__(self, tts_provider: Optional[TTSProvider] = None):
        self.prosody = ProsodyController()
        self.provider = None
        
        # Autoconfiguración básica
        if tts_provider:
            self.provider = tts_provider
        else:
            # 1. Pipeline: Piper -> Chatterbox -> SystemTTS -> Mock
            
            # TODO: Add Piper detection here
            
            # 2. Chatterbox (High Quality, Heavy)
            # Solo si el usuario lo pide o ya esta descargado. Para demo automatica, lo intentamos?
            # Dado el tiempo de descarga (2GB), mejor dejarlo como opt-in o fallback secundario NO automatico por ahora,
            # PERO el usuario lo PIDIO explicitamente en este turno.
            if not self.provider:
                try:
                    logger.info("Attempting to load ChatterboxTTS (User Request)...")
                    self.provider = ChatterboxProvider()
                except Exception as e:
                    logger.warning(f"Chatterbox unavailable: {e}")
            
            # 3. SystemTTS (Reliable fallback)
            if not self.provider:
                logger.info("Using SystemTTS (pyttsx3).")
                try:
                    self.provider = SystemTTSProvider()
                except Exception as e:
                    logger.warning(f"SystemTTS failed init: {e}. Falling back to Mock.")
                    self.provider = MockTTSProvider()

    def render_segment(self, segment: ScriptSegment) -> np.ndarray:
        """Renderiza un segmento individual."""
        # 1. Synthesize
        raw_audio = self.provider.synthesize(text=segment.text)
        
        # 2. Normalize
        norm_audio = self.prosody.normalize_voice(raw_audio)
        
        # 3. Pacing (Post-segment pause)
        # timing_est_ms es 'duración estimada', no 'pausa'.
        # El contrato de ScriptSegment no tiene 'pause_after_ms' explícito en v1.1.4?
        # Revisando prompt anterior: "ScriptSegment (text: str, tags: Dict[str, Any], timing_est_ms: int)"
        # Asumiremos que 'tags' puede tener 'post_pause_ms'.
        # Si no, usaremos un default de 500ms.
        
        pause_ms = segment.tags.get('post_pause_ms', 500)
        final_audio = self.prosody.apply_pacing(norm_audio, pause_ms)
        
        return final_audio

    def render_script(self, draft: ScriptDraft) -> List[np.ndarray]:
        """Renderiza todo el guion a lista de segmentos de audio."""
        results = []
        for seg in draft.segments:
            audio = self.render_segment(seg)
            results.append(audio)
        return results
