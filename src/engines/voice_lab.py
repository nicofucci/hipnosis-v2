"""
REALITY ENGINE v4.0 - VOICE LAB
Modulo dedicado a la síntesis vocal de alta fidelidad.
Responsabilidades:
1. Gestión de ElevenLabs API (v2) con Key Rotatoria/Fija.
2. DSP Pre-Mix: Limpieza quirúrgica (HPF 100Hz + Exciter 3kHz).
"""

import os
import io
import logging
import requests
import numpy as np
import soundfile as sf
import scipy.signal as signal
from dotenv import load_dotenv

logger = logging.getLogger("VoiceLab")

class VoiceLab:
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
        load_dotenv()
        self.api_key = os.getenv("ELEVEN_API_KEY")
        
        # Validation
        if not self.api_key:
            logger.warning("⚠️ No ElevenLabs API Key found in env.")

    def process_voice(self, text: str, voice_id: str, stability: float, similarity: float, style: float) -> np.ndarray:
        """
        Cadena completa: TTS -> DSP Clean -> Return
        """
        logger.info(f"🎙️ VOICE LAB: Generating {len(text)} chars (ID: {voice_id})...")
        
        # 1. Cloud Synthesis
        raw_audio = self._synthesize_elevenlabs(text, voice_id, stability, similarity, style)
        
        # 2. DSP Chain (Maestro Spec)
        clean_audio = self._apply_dsp_cleanse(raw_audio)
        
        return clean_audio

    def _synthesize_elevenlabs(self, text: str, voice_id: str, stability: float, similarity: float, style: float) -> np.ndarray:
        if not self.api_key:
            return self._generate_mock_voice()

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        
        # Convert percentages (0-100) to API floats (0.0-1.0)
        stab = float(stability) / 100.0
        sim = float(similarity) / 100.0
        sty = float(style) / 100.0
        
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": stab,
                "similarity_boost": sim,
                "style": sty,
                "use_speaker_boost": True
            }
        }
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                audio_data = io.BytesIO(response.content)
                data, samplerate = sf.read(audio_data)
                
                # Resample if needed
                if samplerate != self.sample_rate:
                    number_of_samples = round(len(data) * float(self.sample_rate) / samplerate)
                    data = signal.resample(data, number_of_samples)
                
                # Ensure Mono
                if data.ndim == 2:
                    data = np.mean(data, axis=1)
                    
                return data.astype(np.float32)
            else:
                logger.error(f"ElevenLabs Error {response.status_code}: {response.text}")
                return self._generate_mock_voice()
        except Exception as e:
            logger.error(f"API Connection specific error: {e}")
            return self._generate_mock_voice()

    def _apply_dsp_cleanse(self, audio: np.ndarray) -> np.ndarray:
        """
        Maestro Spec:
        1. HPF 100Hz (Remove Rumble/Hum)
        2. Exciter 3kHz (Clarity)
        """
        # 1. HPF 100Hz (Butterworth 2nd order)
        sos_hp = signal.butter(2, 100, 'hp', fs=self.sample_rate, output='sos')
        clean = signal.sosfilt(sos_hp, audio)
        
        # 2. Exciter/Presence Boost @ 3kHz (+3dB Peaking)
        # Using a Peaking EQ implementation
        # A = 10^(Gain/40) -> 3dB approx 1.18
        # Simple implementation using scipy IIR if possible or manually computing biquad coefficients
        # Let's use a simpler approach: signal.lfilter with calculated coeffs
        # Or reuse my parametric_eq from oscillators if I import it?
        # Better: Self-contained implementation to avoid circular deps with sonic engine
        
        clean = self._simple_peaking_eq(clean, 3000, 3.0, 1.0)
        
        return clean

    def _simple_peaking_eq(self, data, freq, gain_db, q):
        # BiQuad implementation
        A = 10 ** (gain_db / 40.0)
        w0 = 2 * np.pi * freq / self.sample_rate
        alpha = np.sin(w0) / (2 * q)
        
        b0 = 1 + alpha * A
        b1 = -2 * np.cos(w0)
        b2 = 1 - alpha * A
        a0 = 1 + alpha / A
        a1 = -2 * np.cos(w0)
        a2 = 1 - alpha / A
        
        return signal.lfilter([b0, b1, b2], [a0, a1, a2], data)

    def _generate_mock_voice(self):
        logger.warning("⚠️ Using MOCK VOICE (Silence)")
        return np.zeros(self.sample_rate * 2, dtype=np.float32)
