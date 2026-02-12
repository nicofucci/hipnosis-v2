"""
REALITY ENGINE - AUDIO RENDERER
Capa física de generación de audio.
Materializa el MixPlan usando procesamiento digital de señales y TTS Neural.
"""

import os
import numpy as np
import soundfile as sf
import torch
import logging
from typing import List
from scipy import signal

from src.core.contracts import MixPlan, TrackSpec, MasteringSpec, ScriptContext

# Intentar importar Chatterbox
try:
    from chatterbox.tts import ChatterboxTTS
    CHATTERBOX_AVAILABLE = True
except ImportError:
    CHATTERBOX_AVAILABLE = False
    print("WARNING: Chatterbox not found. Using MOCK voice.")

logger = logging.getLogger("AudioRenderer")
logger.setLevel(logging.INFO)

class AudioRenderer:
    def __init__(self, sample_rate=48000): # UPGRADED TO 48kHz (Phase 16)
        self.sample_rate = sample_rate
        self.tts_model = None
        
    def _ensure_tts_loaded(self):
        if self.tts_model is None and CHATTERBOX_AVAILABLE:
            logger.info("Cargando modelo Chatterbox TTS...")
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self.tts_model = ChatterboxTTS.from_pretrained(device=device)
            self.sample_rate = self.tts_model.sr # Sincronizar SR con el modelo

    def _generate_pink_noise(self, duration_sec: float) -> np.ndarray:
        """Genera ruido rosa (1/f) normalizado."""
        samples = int(duration_sec * self.sample_rate)
        uneven = samples % 2
        # Generar ruido blanco en dominio de frecuencia
        X = np.random.randn(samples // 2 + 1 + uneven) + 1j * np.random.randn(samples // 2 + 1 + uneven)
        # Aplicar filtro 1/f
        S = np.sqrt(np.arange(len(X)) + 1.) 
        y = (np.fft.irfft(X / S)).real
        if uneven:
            y = y[:-1]
        # Normalize
        return y / (np.max(np.abs(y)) + 1e-9)

    def generate_binaural_wave(self, carrier_hz: float, beat_hz: float, duration_sec: float) -> np.ndarray:
        """
        Genera una capa binaural 'Agradable'.
        Composición: Ruido Rosa (-20dB) + Binaural Tones (-15dB).
        """
        t = np.linspace(0, duration_sec, int(self.sample_rate * duration_sec), endpoint=False)
        
        # 1. Binaural Tones (Pure Sine) - Volumen bajo
        freq_l = carrier_hz - (beat_hz / 2)
        freq_r = carrier_hz + (beat_hz / 2)
        
        tone_l = 0.5 * np.sin(2 * np.pi * freq_l * t)
        tone_r = 0.5 * np.sin(2 * np.pi * freq_r * t)
        
        # Panning suave para evitar fatiga total (mascareo)
        binaural_mix = np.stack([tone_l, tone_r], axis=1) * 0.20
        
        # 2. Pink Noise Texture - Volumen medio (Masking)
        # Stereo independiente para espacialidad
        noise_l = self._generate_pink_noise(duration_sec)
        noise_r = self._generate_pink_noise(duration_sec)
        
        noise_mix = np.stack([noise_l, noise_r], axis=1) * 0.15
        
        # 3. Sumar capas
        final_mix = binaural_mix + noise_mix
        return final_mix



    def _get_voice_params(self, context: ScriptContext = None) -> dict:
        """Deriva parámetros de TTS basados en el contexto emocional."""
        defaults = {
            "exaggeration": 0.5,
            "temperature": 0.8,
            "cfg_weight": 0.5
        }
        
        if not context:
            return defaults
            
        mood = context.current_mood
        params = defaults.copy()
        
        if mood == "anxious":
            # Voz muy calmada, monótona, segura
            params["exaggeration"] = 0.3
            params["temperature"] = 0.6
        elif mood == "tired":
            # Voz suave, relajada
            params["exaggeration"] = 0.4
            params["temperature"] = 0.7
        elif mood == "excited":
            # Voz un poco más viva inicialmente
            params["exaggeration"] = 0.6
            params["temperature"] = 0.9
            
        return params

    def generate_voice(self, text: str, **kwargs) -> np.ndarray:
        """Genera la voz usando Chatterbox o Mock. Procesa por chunks para evitar OOM."""
        if CHATTERBOX_AVAILABLE:
            self._ensure_tts_loaded()
            
            # Defaults combinados con kwargs
            params = {
                "exaggeration": 0.5, 
                "temperature": 0.8,
                "cfg_weight": 0.5
            }
            params.update(kwargs)
            
            logger.info(f"Generando voz con params: {params} (Longitud texto: {len(text)})")
            
            # HIPNOTIC PACING STRATEGY (v3.4)
            # Dividir por oraciones para forzar pausas lentas y profundas
            import re
            # Split by punctuation followed by space or newline
            raw_chunks = re.split(r'(?<=[.?!])\s+', text)
            chunks = [c.strip() for c in raw_chunks if c.strip()]
            
            audio_segments = []
            
            import torch
            
            for i, chunk in enumerate(chunks):
                if not chunk: continue
                logger.info(f"Generando frase {i+1}/{len(chunks)} ({len(chunk)} chars)")
                
                try:
                    # Generate devuelve tensor (1, muestras)
                    with torch.no_grad():
                        wav_tensor = self.tts_model.generate(
                            chunk, 
                            exaggeration=params.get("exaggeration"),
                            temperature=params.get("temperature"),
                            cfg_weight=params.get("cfg_weight")
                        )
                        wav_numpy = wav_tensor.squeeze().cpu().numpy()
                        audio_segments.append(wav_numpy)
                        
                        # HYPNOTIC PAUSE: 3.0 Seconds between thoughts
                        # Espacio para que el usuario visualice la instrucción
                        silence = np.zeros(int(self.sample_rate * 3.0))
                        audio_segments.append(silence)
                        
                    # Agresiva limpieza de memoria entre chunks
                    del wav_tensor
                    torch.cuda.empty_cache()
                    
                except Exception as e:
                    logger.error(f"Error generando chunk {i}: {e}")
                    # En caso de error en un chunk, continuamos o insertamos silencio
                    # para no perder toda la sesión
                    pass

            if not audio_segments:
                logger.warning("No se generó audio. Retornando silencio.")
                return np.zeros(int(self.sample_rate * 1.0))
            
            # v3.4: Aggressive memory cleanup for 30-min sessions
            import gc
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            return np.concatenate(audio_segments)
        else:
            # Mock Voice: Ruido con envolvente
            duration = 2.0
            t = np.linspace(0, duration, int(self.sample_rate * duration), endpoint=False)
            noise = np.random.normal(0, 0.1, len(t))
            envelope = np.exp(-3 * t)
            return noise * envelope

    def _generate_cloud_voice(self, text: str, voice_id: str = "TxGEqnHWrfWFTfGW9XjX", target_duration_sec: float = None) -> np.ndarray:
        """
        Genera voz usando ElevenLabs con soporte para etiquetas [pausa de X segundos].
        
        FASE 1 HOTFIX (Time-Stretch):
        Si se proporciona target_duration_sec, el sistema distribuye automáticamente
        el tiempo sobrante entre las pausas para que la sesión dure exactamente ese tiempo.
        
        Args:
            text: Script con etiquetas [pausa de X segundos/minutos]
            voice_id: ID de voz de ElevenLabs
            target_duration_sec: Duración objetivo en segundos (ej: 1200 para 20 min)
        
        Returns:
            Audio numpy array con duración exacta si target_duration_sec está especificado
        """
        import re
        
        # PHASE 1: Parse script y genera segmentos con metadata
        # Regex: [pausa de 15 segundos] o [pausa de 5 minutos]
        parts = re.split(r'\[pausa de (\d+) (segundos?|minutos?)\]', text, flags=re.IGNORECASE)
        # Structure: [text, dur, unit, text, dur, unit, text...]
        
        # Silence templates
        silence_sent = np.zeros(int(self.sample_rate * 2.0))  # 2s inter-sentence
        silence_05 = np.zeros(int(self.sample_rate * 0.5))    # Nico padding
        
        # Storage for segments WITH metadata for time-stretch calculation
        segments = []  # List of {'type': 'voice'|'pause', 'audio': ndarray, 'duration': float, 'is_explicit_pause': bool}
        
        idx = 0
        while idx < len(parts):
            # 1. Process Text Chunk
            chunk_text = parts[idx]
            if chunk_text and chunk_text.strip():
                # OPTIMIZATION: Normalize ellipsis
                clean_chunk = chunk_text.replace("...", ".")
                
                # Apply Nico Logic + Sentence Logic
                nico_segments = clean_chunk.split("Nico")
                
                for i_nico, big_segment in enumerate(nico_segments):
                    # Split sentences
                    if big_segment.strip():
                        sentences = [s.strip() for s in re.split(r'(?<=[.?!])\s+', big_segment) if s.strip()]
                        for sent in sentences:
                            # Filter empty
                            if not sent or (len(sent) < 2 and not sent[0].isalnum()): 
                                continue
                            
                            # Generate voice
                            audio = self._call_elevenlabs_api(sent, voice_id)
                            segments.append({
                                'type': 'voice',
                                'audio': audio,
                                'duration': len(audio) / self.sample_rate,
                                'is_explicit_pause': False
                            })
                            
                            # Standard 2s inter-sentence pause
                            segments.append({
                                'type': 'pause',
                                'audio': silence_sent,
                                'duration': 2.0,
                                'is_explicit_pause': False
                            })
                    
                    # Inject Nico
                    if i_nico < len(nico_segments) - 1:
                        segments.append({'type': 'pause', 'audio': silence_05, 'duration': 0.5, 'is_explicit_pause': False})
                        
                        nico_audio = self._call_elevenlabs_api("Nico", voice_id)
                        segments.append({
                            'type': 'voice',
                            'audio': nico_audio,
                            'duration': len(nico_audio) / self.sample_rate,
                            'is_explicit_pause': False
                        })
                        
                        segments.append({'type': 'pause', 'audio': silence_05, 'duration': 0.5, 'is_explicit_pause': False})
            
            # 2. Process Explicit Pause Tag
            if idx + 2 < len(parts):
                try:
                    dur_val = int(parts[idx+1])
                    unit_str = parts[idx+2].lower()
                    
                    duration_sec = dur_val
                    if 'minuto' in unit_str:
                        duration_sec *= 60
                    
                    logger.info(f"⏳ Etiqueta de Pausa Explícita: {duration_sec}s")
                    
                    # Mark as EXPLICIT pause (these will be expanded)
                    pause_audio = np.zeros(int(self.sample_rate * duration_sec))
                    segments.append({
                        'type': 'pause',
                        'audio': pause_audio,
                        'duration': duration_sec,
                        'is_explicit_pause': True  # KEY: This can be stretched
                    })
                except Exception as e:
                    logger.error(f"Error parseando pausa: {e}")
            
            idx += 3
        
        if not segments:
            return np.zeros(int(self.sample_rate))
        
        # PHASE 2: Time-Stretch Calculation (if target_duration_sec provided)
        if target_duration_sec is not None and target_duration_sec > 0:
            # Calculate current total duration
            total_voice_duration = sum(seg['duration'] for seg in segments if seg['type'] == 'voice')
            total_pause_duration = sum(seg['duration'] for seg in segments if seg['type'] == 'pause')
            current_total = total_voice_duration + total_pause_duration
            
            # Detect gap
            gap_to_fill = target_duration_sec - current_total
            
            logger.info(f"🎯 TIME-STRETCH ANALYSIS:")
            logger.info(f"   Voice Duration: {total_voice_duration:.2f}s")
            logger.info(f"   Pause Duration: {total_pause_duration:.2f}s")
            logger.info(f"   Current Total: {current_total:.2f}s")
            logger.info(f"   Target: {target_duration_sec:.2f}s")
            logger.info(f"   Gap to Fill: {gap_to_fill:.2f}s")
            
            if gap_to_fill > 0:
                # Count explicit pauses (the ones from [pausa de X] tags)
                explicit_pauses = [seg for seg in segments if seg['type'] == 'pause' and seg['is_explicit_pause']]
                num_explicit_pauses = len(explicit_pauses)
                
                if num_explicit_pauses > 0:
                    # Distribute gap among explicit pauses
                    extra_per_pause = gap_to_fill / num_explicit_pauses
                    logger.info(f"   Distributing +{extra_per_pause:.2f}s to each of {num_explicit_pauses} explicit pauses")
                    
                    # Expand explicit pauses
                    for seg in segments:
                        if seg['type'] == 'pause' and seg['is_explicit_pause']:
                            original_duration = seg['duration']
                            expanded_duration = original_duration + extra_per_pause
                            
                            # Regenerate silence with expanded duration
                            seg['audio'] = np.zeros(int(self.sample_rate * expanded_duration))
                            seg['duration'] = expanded_duration
                            
                            logger.debug(f"   Pause expanded: {original_duration:.1f}s → {expanded_duration:.1f}s")
                else:
                    # No explicit pauses found, add one massive pause at the end
                    logger.warning(f"   No explicit pauses found. Adding {gap_to_fill:.2f}s silence at end.")
                    segments.append({
                        'type': 'pause',
                        'audio': np.zeros(int(self.sample_rate * gap_to_fill)),
                        'duration': gap_to_fill,
                        'is_explicit_pause': True
                    })
            elif gap_to_fill < 0:
                logger.warning(f"⚠️ Content EXCEEDS target by {abs(gap_to_fill):.2f}s. Cannot compress.")
        
        # PHASE 3: Concatenate all segments
        final_audio_segments = [seg['audio'] for seg in segments]
        final_audio = np.concatenate(final_audio_segments)
        
        final_duration = len(final_audio) / self.sample_rate
        logger.info(f"✅ Voice Track Generated: {final_duration:.2f}s")
        
        return final_audio

    def _call_elevenlabs_api(self, text: str, voice_id: str) -> np.ndarray:
        """Llamada directa a la API de ElevenLabs"""
        import requests
        from dotenv import load_dotenv
        import io
        load_dotenv()
        
        api_key = os.getenv("ELEVEN_API_KEY")
        if not api_key:
            logger.error("❌ No ELEVEN_API_KEY found.")
            return self.generate_voice(text)

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.35, 
                "similarity_boost": 0.80, # v3.1 Param: 80%
                "style": 0.0,
                "use_speaker_boost": True
            }
        }
        
        try:
            # logger.info(f"☁️ ElevenLabs API: '{text[:20]}...'")
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 200:
                audio_data = io.BytesIO(response.content)
                data, samplerate = sf.read(audio_data)
                
                if samplerate != self.sample_rate:
                    try:
                        number_of_samples = round(len(data) * float(self.sample_rate) / samplerate)
                        data = signal.resample(data, number_of_samples)
                    except Exception as resample_err:
                        logger.warning(f"Resample failed: {resample_err}")
                
                return data
            else:
                logger.error(f"ElevenLabs Error {response.status_code}: {response.text}")
                return self.generate_voice(text)
                
        except Exception as e:
            logger.error(f"ElevenLabs Exception: {e}")
            return self.generate_voice(text)

    def _apply_low_pass(self, sig: np.ndarray, cutoff: float = 5000) -> np.ndarray:
        """Applies 5kHz LPF for 'Amigdala Safe' voice (Phase 16)."""
        sos = signal.butter(2, cutoff, 'lp', fs=self.sample_rate, output='sos')
        if sig.ndim == 2:
            l = signal.sosfilt(sos, sig[:, 0])
            r = signal.sosfilt(sos, sig[:, 1])
            return np.column_stack((l, r))
        return signal.sosfilt(sos, sig)

    def _apply_sidechain(self, music: np.ndarray, voice: np.ndarray, attack_ms: float = 5, release_ms: float = 800, ratio: float = 3.0) -> np.ndarray:
        """
        Ducks music volume when voice is present.
        """
        # 1. Compute Voice Envelope
        if voice.ndim == 2:
            voice_mono = np.mean(voice, axis=1)
        else:
            voice_mono = voice
            
        # Rectify
        abs_voice = np.abs(voice_mono)
        
        # Envelope Follower (Attack/Release)
        n_samples = len(abs_voice)
        envelope = np.zeros(n_samples, dtype=np.float32)
        
        att_coef = np.exp(-1.0 / (attack_ms * self.sample_rate / 1000.0))
        rel_coef = np.exp(-1.0 / (release_ms * self.sample_rate / 1000.0))
        
        # Simple loop (could be optimized with C or Numba, but Python loop for 10 min audio is slow. 
        # Using scipy lfilter approximation for speed)
        # We use a simple max-smear or lfilter.
        # Let's use simple smoothing for now to avoid Python loop delay
        
        # Fast Envelope: LPF at ~5Hz
        sos_env = signal.butter(1, 5, 'lp', fs=self.sample_rate, output='sos')
        envelope = signal.sosfilt(sos_env, abs_voice)
        envelope = np.clip(envelope, 0, 1) * 2.0 # Boost detection sensitivity
        
        # 2. Calculate Gain Reduction
        # Threshold 0.01 (-40dB)
        # If > Thresh, reduce gain by ratio
        
        # Inverse mapping: More envelope -> Less Gain
        # gain = 1.0 - (envelope * factor)
        ducking = 1.0 - (np.tanh(envelope * ratio) * 0.4) # Max 40% reduction (-4dB approx)
        
        # Ensure minimum gain 0.3
        ducking = np.clip(ducking, 0.3, 1.0)
        
        # 3. Apply
        if music.ndim == 2:
            return music * ducking[:, np.newaxis]
        return music * ducking

    def _apply_inverse_sidechain_logic(self, music: np.ndarray, voice: np.ndarray, attack_ms: float, release_ms: float, boost_factor: float = 1.1) -> np.ndarray:
        """
        Applies standard ducking when voice active, and BOOSTS music when voice silent.
        """
         # 1. Compute Voice Envelope
        if voice.ndim == 2: voice_mono = np.mean(voice, axis=1)
        else: voice_mono = voice
            
        abs_voice = np.abs(voice_mono)
        sos_env = signal.butter(1, 5, 'lp', fs=self.sample_rate, output='sos')
        envelope = signal.sosfilt(sos_env, abs_voice)
        envelope = np.clip(envelope * 2.0, 0, 1) # Normalized detection
        
        # 2. Gain Calculation
        # If envelope > 0.1 -> Duck towards 0.6
        # If envelope < 0.1 -> Boost towards 1.1
        
        # Gain Curve: Start at 1.1 (Boost). Subtract envelope influence.
        # Max Ducking: 0.6.
        # Formula: Gain = 1.1 - (envelope * 0.5) 
        # If env=1.0 -> Gain=0.6. If env=0.0 -> Gain=1.1.
        
        gain_curve = boost_factor - (envelope * (boost_factor - 0.6))
        
        # Smooth the gain curve to avoid clicks
        sos_smooth = signal.butter(1, 2, 'lp', fs=self.sample_rate, output='sos')
        gain_curve = signal.sosfilt(sos_smooth, gain_curve)
        
        # Apply
        if music.ndim == 2:
             return music * gain_curve[:, np.newaxis]
        return music * gain_curve

    def render_mix(self, mix_plan: MixPlan, script_text: str, output_path: str, context: ScriptContext = None, voice_seed_path: str = None, use_cloud_voice: bool = True, use_vocoder: bool = False, duration_sec: float = 1800.0, external_voice_audio: np.ndarray = None, mastering_options: dict = None):
        """Renderiza la sesión completa y guarda el archivo en 24-bit."""
        logger.info(f"Renderizando sesión a {output_path} (Duration: {duration_sec}s, Hi-Fi 48kHz)...")
        
        # Options defaults
        if mastering_options is None: mastering_options = {"sidechain": True, "pitch_shift": False}
        
        # 0. Configurar voz según contexto (si generamos internamente)
        voice_params = self._get_voice_params(context)
        if voice_seed_path:
             voice_params['audio_prompt_path'] = voice_seed_path
        
        # 1. Obtener Voz (Track Principal)
        if external_voice_audio is not None:
             logger.info("🎤 Using External Voice Audio (Voice Lab)...")
             voice_audio = external_voice_audio
        elif use_cloud_voice:
            # Marcus Voice ID default (v3.1)
            # FASE 1 HOTFIX: Pass target_duration_sec for time-stretch
            voice_audio = self._generate_cloud_voice(
                script_text, 
                voice_id="TxGEqnHWrfWFTfGW9XjX",
                target_duration_sec=duration_sec  # Enable time-stretch to fill exact duration
            )
        else:
            voice_audio = self.generate_voice(script_text, **voice_params)
        
        # UPGRADE: Vocoder (888Hz Abundance Carrier)
        if use_vocoder:
             logger.info("APPLYING VOCODER (888Hz)...")
             from src.sonic.oscillators import apply_vocoder_modulation, generate_sine_wave
             # Generate Carrier
             carrier_wave = generate_sine_wave(888.0, duration_sec=len(voice_audio)/self.sample_rate, sample_rate=self.sample_rate)
             # Modulate
             voice_vocoded = apply_vocoder_modulation(carrier_wave, voice_audio, self.sample_rate)
             
             # Robust blending (fix off-by-one errors)
             min_L = min(len(voice_audio), len(voice_vocoded))
             voice_audio = (voice_audio[:min_L] * 0.4) + (voice_vocoded[:min_L] * 0.6)
             
        # UPGRADE: Voice DSP Chain (Reality DSP v2.7)
        # Voice Lab V4.0 might have already applied DSP.
        # Ideally Voice Lab returns CLEAN audio.
        # But here we apply "Mix Effects" (Reverb, Haas, Pitch).
        # We assume Voice Lab did HPF/Exciter.
        # If internal gen, we might miss HPF.
        # PROCEED with Safety: DSP here won't hurt if already clean, but avoiding double EQ is better.
        # Let's assume this renderer is the Master Mix. It adds Reverb/Delay/Pitch.
        # EQ should check if it was external. But user wants Modular logic.
        # If external, skip Pre-EQ? Or re-apply?
        # User prompt: "Voice Lab ... apply HPF... Exciter".
        # So Master Mix adds Sidechain & Harmonization.
        # Pitch Shift is requested in Master Mix.
        
        # So: Setup Voice Audio (Eq'd from Lab).
        # Apply Pitch Shift (if enabled).
        # Apply Reverb/Haas.
        
        # Skip EQ if external? No easy way to know if it's external in 100% cases if I don't use flag.
        # I'll apply the Pre-EQ anyway as "Maestro Polish".
        
        from src.sonic.oscillators import parametric_eq, simple_reverb
        
        # A. Pre-EQ: Clean Mud & Boost Shine (Maestro Spec)
        # HPF 120Hz (-12dB/oct approx with shelf or real HPF)
        mask_eq = (external_voice_audio is None) # Only apply strong EQ if not from Voice Lab
        # Actually user said Voice Lab does HPF 100Hz. This renderer does 120Hz. Close enough.
        # Let's apply it lightly or keep it for internal gen.
        # I'll keep it active for safety (double cleaning 100 vs 120 is fine).

        # Using High Pass Filter type if available, otherwise Low Shelf with huge cut.
        # parametric_eq supports 'peaking' and 'low_shelf'. I should implement 'high_pass' or use simple IIR.
        # Let's use signal.butter highpass for 120Hz.
        sos_hpf = signal.butter(2, 120, 'hp', fs=self.sample_rate, output='sos')
        if voice_audio.ndim == 2:
             voice_audio[:, 0] = signal.sosfilt(sos_hpf, voice_audio[:, 0])
             voice_audio[:, 1] = signal.sosfilt(sos_hpf, voice_audio[:, 1])
        else:
             voice_audio = signal.sosfilt(sos_hpf, voice_audio)

        # High Shelf 5000Hz +3dB (Air)
        # Simplified as Peaking with low Q (0.7) centered at 5kHz
        # Or implement Shelf. Let's use Peaking 5kHz +3dB Q=0.5 for broad lift.
        voice_audio = parametric_eq(voice_audio, freq=5000.0, gain_db=3.0, q=0.5, type="peaking", sample_rate=self.sample_rate)

        # 2. Pitch Shift F0 (Mandatory -19.3Hz equiv)
        # "Mantener formantes" -> Librosa lo intenta por defecto con time-stretch/resample pipeline.
        # Controlled by Mastering Options
        if mastering_options.get('pitch_shift', False):
            pitch_steps = -3.0 # Aproximación de -19.3Hz en fundamental grave
            import librosa
            try:
                # Need Mono for librosa usually or handle stereo carefully
                # Librosa handles multi-channel in modern versions, but safer to do per-channel if stereo
                # Actually pitch_shift supports multi-channel? Docs say y: np.ndarray [shape=(..., n)]? No (n,).
                if voice_audio.ndim == 2:
                     # Split
                     l = librosa.effects.pitch_shift(voice_audio[:, 0], sr=self.sample_rate, n_steps=pitch_steps)
                     r = librosa.effects.pitch_shift(voice_audio[:, 1], sr=self.sample_rate, n_steps=pitch_steps)
                     voice_audio = np.column_stack((l, r))
                else:
                     voice_audio = librosa.effects.pitch_shift(voice_audio, sr=self.sample_rate, n_steps=pitch_steps)
                logger.info("Pitch Shift Applied (-3 semitones)")
            except Exception as e:
                logger.error(f"Pitch shift failed: {e}")
        else:
            logger.info("Pitch Shift Bypass")

        
        # B. Strict LPF 5kHz (Butterworth Order 4) - Mandatory
        sos_lpf = signal.butter(4, 5000, 'lp', fs=self.sample_rate, output='sos')
        if voice_audio.ndim == 2:
             l = signal.sosfilt(sos_lpf, voice_audio[:, 0])
             r = signal.sosfilt(sos_lpf, voice_audio[:, 1])
             voice_audio = np.column_stack((l, r))
        else:
             voice_audio = signal.sosfilt(sos_lpf, voice_audio)
        
        # C. Plate Reverb (v3.0)
        # Simulated using simple_reverb with specific mix
        # "Plate" usually implies dense, short-ish decay. 0.3s room is close to short plate.
        # C. Plate Reverb (v3.0) -> v3.1 Reverb Espacial (Hall)
        # Mix 5% Hall
        voice_audio = simple_reverb(voice_audio, sample_rate=self.sample_rate, mix=0.05)
        
        # 3. Haas Effect (Stereo Widening)
        # Nico Trigger: 25ms if Nico, else 20ms
        haas_delay = 25.0 if "Nico" in script_text or (context and context.user_name == "Nico") else 20.0
        
        # Check if mono, make stereo via Haas
        if voice_audio.ndim == 1:
             # Create empty stereo
             # Left = original, Right = Delayed
             delay_samples = int((haas_delay / 1000.0) * self.sample_rate)
             right_ch = np.zeros_like(voice_audio)
             # Pad right channel to fit delay if needed or just roll
             # Correct Haas: Delay one channel.
             right_ch[delay_samples:] = voice_audio[:-delay_samples]
             voice_audio = np.column_stack((voice_audio, right_ch))
        elif voice_audio.ndim == 2:
             # If already stereo (from Cloud), apply delay to right channel
             left = voice_audio[:, 0]
             right = voice_audio[:, 1]
             delay_samples = int((haas_delay / 1000.0) * self.sample_rate)
             right_delayed = np.zeros_like(right)
             right_delayed[delay_samples:] = right[:-delay_samples]
             voice_audio = np.column_stack((left, right_delayed))
        
        voice_len_samples = voice_audio.shape[0]
        voice_duration_sec = voice_len_samples / self.sample_rate
        
        # Forced Duration padding from Plan
        # If mix_plan has duration, use it.
        # But we must ensure the file is at least 30 mins if requested.
        # Here we just pad the voice track.
        
        voice_len_samples = voice_audio.shape[0]
        voice_duration_sec = voice_len_samples / self.sample_rate
        
        # --- ABSOLUTE DURATION FIX v3.3 ---
        # Respect user requested duration.
        # If voice is longer than requested duration, we extend.
        # If voice is shorter, we pad to requested duration.
        
        target_duration = duration_sec
        padded_duration = max(voice_duration_sec + 5.0, target_duration)
        
        final_len_samples = int(padded_duration * self.sample_rate)
        
        # Buffer de Mezcla (Stereo)
        master_buffer = np.zeros((final_len_samples, 2), dtype=np.float32)
        
        # Insertar Voz
        # Centrada en el tiempo (inicio + 1s por ejemplo)
        # O en los primeros minutos si es larga.
        start_idx = int(0.5 * self.sample_rate) # Start voice at 0.5s
        end_idx = start_idx + voice_len_samples
        
        if end_idx > final_len_samples:
             # Should not happen with max() logic above, but safety expansion
             master_buffer = np.zeros((end_idx + 1000, 2), dtype=np.float32)
             # Re-assign padded_duration for downstream use? 
             # Trance gen usually takes explicit duration.
        
        # Add Voice to Buffer
        # NOTE: We keep voice separate for Sidechain calculation first!
        voice_track_full = np.zeros(master_buffer.shape, dtype=np.float32) # Ensure shape match (N, 2)
        
        # Handle Mono Voice insertion into Stereo Track
        if voice_audio.ndim == 2:
             voice_track_full[start_idx:end_idx] = voice_audio * 0.95
        else:
             # Should be stereo from Haas, but safety check
             voice_track_full[start_idx:end_idx, 0] = voice_audio * 0.95
             voice_track_full[start_idx:end_idx, 1] = voice_audio * 0.95 
        
        # 2. Tracks del MixPlan (Binaural / Ambiente / Trance)
        music_bus = np.zeros_like(master_buffer)
        
        for track in mix_plan.tracks:
            if track.type == 'binaural' and track.source_type == 'generator':
                # Parse ref: gen:binaural:carrier:beat OR gen:trance:key:carrier:beat
                parts = track.source_ref.split(':')
                gen_type = parts[1] # 'binaural' or 'trance'
                
                wave_data = None
                
                if gen_type == 'trance':
                    # Trance Engine Delegation
                    profile_key = parts[2]
                    
                    from src.sonic.trance_presets import get_trance_profile
                    from src.sonic.trance_engine import TranceGenerator
                    
                    logger.info(f"🌌 Renderizando Capa TRANCE ENGINE (Perfil: {profile_key})...")
                    
                    profile = get_trance_profile(profile_key)
                    trance_gen = TranceGenerator(sample_rate=self.sample_rate)
                    wave_data = trance_gen.generate_trance_session(profile, padded_duration)
                    
                else:
                    # Legacy Binaural
                    carrier = float(parts[2])
                    beat = float(parts[3])
                    wave_data = self.generate_binaural_wave(carrier, beat, padded_duration)
                
                if wave_data is not None:
                    # Ajustar longitud si difiere por redondeo
                    min_len = min(len(wave_data), len(music_bus))
                    
                    # Sumar con ganancia (convertir dB a lineal)
                    gain_linear = 10 ** (track.gain_db / 20.0)
                    music_bus[:min_len] += wave_data[:min_len] * gain_linear
            
            elif track.source_type == 'file':
                # Load External File (e.g. Sonic Bed or Music)
                try:
                    # Remove 'file:' prefix if present
                    path_ref = track.source_ref
                    if path_ref.startswith('file:'):
                        path_ref = path_ref[5:]
                    
                    # Ensure path is relative to safe root (storage or project)
                    # For now assume path_ref is relative to CWD if not absolute (contracts validation blocks absolute)
                    # But better to anchor it. main.py usually sends "storage/filename.wav"
                    
                    full_path = os.path.abspath(path_ref) 
                    logger.info(f"📂 Loading Track File: {full_path}")
                    
                    if not os.path.exists(full_path):
                        logger.error(f"Track not found: {full_path}")
                        continue
                        
                    import librosa
                    # Load with resampling to match project rate
                    y, _ = librosa.load(full_path, sr=self.sample_rate, mono=False)
                    
                    # Handle Channels (Make Stereo)
                    if y.ndim == 1:
                        # Mono to Stereo
                        y = np.column_stack((y, y))
                    else:
                        # (2, N) -> (N, 2) check
                        if y.shape[0] == 2 and y.shape[1] > 2:
                            y = y.T
                    
                    # Handle Duration / Loop
                    # If track needs to fit 'padded_duration'
                    target_len = music_bus.shape[0]
                    current_len = y.shape[0]
                    
                    if track.loop and current_len < target_len:
                        repeats = int(np.ceil(target_len / current_len))
                        y = np.tile(y, (repeats, 1))
                        y = y[:target_len]
                    
                    # Apply Gain
                    gain_linear = 10 ** (track.gain_db / 20.0)
                    
                    # Mix
                    min_len = min(len(y), len(music_bus))
                    music_bus[:min_len] += y[:min_len] * gain_linear
                    
                except Exception as e:
                    logger.error(f"Error loading track {track.source_ref}: {e}")
                    continue
        
        
        # STATIC SCOOP (Maestro Spec): Limpieza espectral preventiva
        # Cut 200-1000Hz range (-3dB) in music to leave space for voice warmth/body.
        # Center approx 600Hz, Broad Q.
        from src.sonic.oscillators import parametric_eq
        music_bus = parametric_eq(music_bus, freq=600.0, gain_db=-4.0, q=0.5, type="peaking", sample_rate=self.sample_rate)
        
        # UPGRADE: Inverse Sidechain / Ducking v3.0
        # Request: "Bajar 15% instantáneamente" -> Factor 0.85.
        # Previous logic was complex "Boost/Duck".
        # Let's verify _apply_inverse_sidechain_logic behavior or simplify.
        # If we want simple ducking:
        # When voice active -> Music Gain = 0.85 (-1.5dB approximately).
        
        # We'll use a simplified direct application for v3.0 precision.
        # Ensure 'Simple Sidechain' behavior with rapid attack/release for "Instant" feel.
        
        if mastering_options.get('sidechain', True):
            # 1. Voice Envelope
            if voice_track_full.ndim == 2: env = np.abs(np.mean(voice_track_full, axis=1))
            else: env = np.abs(voice_track_full)
            
            # Smooth lightly (50ms)
            sos_env = signal.butter(1, 20, 'lp', fs=self.sample_rate, output='sos')
            env = signal.sosfilt(sos_env, env)
            env = np.clip(env * 4.0, 0, 1.0) # Sensitivity boost
            
            # 2. Gain Map
            # If env=1.0 -> Gain=0.6 (-4dB). If env=0.0 -> Gain=1.0.
            # formula: 1.0 - (env * 0.4)
            ducking_curve = 1.0 - (np.clip(env, 0, 1.0) * 0.4)
            
            if music_bus.ndim == 2:
                 music_bus *= ducking_curve[:, np.newaxis]
            else:
                 music_bus *= ducking_curve
        else:
            logger.info("Sidechain Bypass")
        
        # Sum Master
        master_buffer = music_bus + voice_track_full
        
        # 3. Mastering (Limiter simple)
        # Normalizar si pica > -1dB
        peak = np.max(np.abs(master_buffer))
        target_peak = 10 ** (-1.0 / 20.0) # -1 dB
        
        if peak > target_peak:
            logger.info("Limitando pico...")
            master_buffer = master_buffer * (target_peak / peak)
            
        # 4. Guardar (24-bit PCM)
        sf.write(output_path, master_buffer, self.sample_rate, subtype='PCM_24')
        logger.info("Renderizado completado (24-bit).")
