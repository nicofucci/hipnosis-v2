
import unittest
from unittest.mock import MagicMock, patch
import numpy as np
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import libs to ensure they are in sys.modules for patching
import requests
import librosa
from scipy import signal
import soundfile

from src.sonic.audio_renderer import AudioRenderer
from src.core.contracts import MixPlan, TrackSpec

class TestElevenIntegration(unittest.TestCase):
    
    def setUp(self):
        self.renderer = AudioRenderer(sample_rate=48000)

    @patch('requests.post')
    @patch('os.getenv')
    @patch('soundfile.read')
    def test_nico_injection_logic(self, mock_sf_read, mock_getenv, mock_post):
        # Setup Mocks
        mock_getenv.return_value = "fake_key"
        
        # Mock response from ElevenLabs
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b"fake_mp3_data"
        mock_post.return_value = mock_response
        
        # Mock soundfile read to return 1 sec of audio per call
        fake_audio = np.ones(48000) # 1 sec
        mock_sf_read.return_value = (fake_audio, 48000)

        # Call with "Nico"
        result = self.renderer._generate_cloud_voice("Hello Nico friend")

        # Logic checks
        # "Hello " (1s) + Silence (0.5s) + "Nico" (1s) + Silence (0.5s) + " friend" (1s)
        # Total audio length should be approx:
        # 48000 + 24000 + 48000 + 24000 + 48000 = 192000 samples
        
        expected_len = 48000 * 3 + 24000 * 2
        self.assertEqual(len(result), expected_len, f"Expected {expected_len}, got {len(result)}")

        # Verify calls to API
        # Should be called 3 times
        self.assertEqual(mock_post.call_count, 3)
        
        # Verify params in one of the calls
        args, kwargs = mock_post.call_args_list[0]
        json_body = kwargs['json']
        self.assertEqual(json_body['voice_settings']['stability'], 0.35)
        self.assertEqual(json_body['voice_settings']['similarity_boost'], 0.75)
        self.assertTrue(json_body['voice_settings']['use_speaker_boost'])

    @patch('librosa.effects.pitch_shift')
    @patch('scipy.signal.butter')
    @patch('scipy.signal.sosfilt')
    @patch('src.sonic.audio_renderer.AudioRenderer._generate_cloud_voice')
    def test_dsp_chain_params(self, mock_gen_voice, mock_sosfilt, mock_butter, mock_pitch_shift):
        # Setup
        # Return 1 sec audio
        mock_gen_voice.return_value = np.zeros(48000)
        mock_pitch_shift.return_value = np.zeros(48000)
        # Mock sosfilt to just return the input signal (identity)
        mock_sosfilt.side_effect = lambda sos, x: x
        
        # MixPlan
        plan = MixPlan(tracks=[])
        
        # Run logic that calls DSP
        # We need a dummy output path
        self.renderer.render_mix(plan, "test script", "test_output.wav", use_cloud_voice=True)

        # Verify Pitch Shift Call
        # Should be called with n_steps = -3.0
        mock_pitch_shift.assert_called()
        args, kwargs = mock_pitch_shift.call_args
        self.assertEqual(kwargs['n_steps'], -3.0)

        # Verify LPF Order correctness (Strict Order 4)
        # We need to find the call with cutoff=5000
        lpf_call_found = False
        for call in mock_butter.call_args_list:
            args, _ = call
            # args: (order, cutoff, type, ...)
            if len(args) >= 2 and args[1] == 5000:
                self.assertEqual(args[0], 4, f"LPF Order should be 4, got {args[0]}")
                lpf_call_found = True
        
        self.assertTrue(lpf_call_found, "LPF 5kHz not called")

if __name__ == '__main__':
    unittest.main()
