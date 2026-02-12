import numpy as np
import soundfile as sf
import os
import io

def generate_binaural(carrier_freq, beat_freq, duration_sec=600, sample_rate=44100):
    """
    Generates a true stereo binaural beat.
    Left Channel = carrier_freq
    Right Channel = carrier_freq + beat_freq
    
    Args:
        carrier_freq (float): Base frequency in Hz.
        beat_freq (float): The desired brainwave frequency (e.g., 6Hz for Theta).
        duration_sec (int): Duration in seconds.
        sample_rate (int): Sample rate.
        
    Returns:
        np.ndarray: Stereo audio array (samples, 2).
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # Generate pure sine waves
    left_channel = np.sin(2 * np.pi * carrier_freq * t)
    right_channel = np.sin(2 * np.pi * (carrier_freq + beat_freq) * t)
    
    # Stereo Stack
    stereo_signal = np.column_stack((left_channel, right_channel))
    
    # Amplitude Envelope (Fade In/Out 2s)
    fade_len = int(2 * sample_rate)
    if fade_len < len(t) // 2:
        fade_in = np.linspace(0, 1, fade_len)
        fade_out = np.linspace(1, 0, fade_len)
        
        # Apply to both channels
        envelope = np.ones_like(left_channel)
        envelope[:fade_len] = fade_in
        envelope[-fade_len:] = fade_out
        
        stereo_signal[:, 0] *= envelope
        stereo_signal[:, 1] *= envelope
        
    # Safety LPF (Low Pass Filter simulation) - attenuating high frequencies
    # For now, simple amplitude reduction to prevent digital harshness if freq > 1000
    if carrier_freq > 1000:
        stereo_signal *= 0.8
        
    return stereo_signal

def generate_solfeggio(freq, mode='tone', duration_sec=300, sample_rate=44100):
    """
    Generates a Solfeggio frequency tone.
    
    Args:
        freq (float): Solfeggio frequency (e.g., 528Hz).
        mode (str): 'tone' (pure sine) or 'embedded' (modulated noise - todo).
        duration_sec (int): Duration.
        
    Returns:
        np.ndarray: Stereo audio array.
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    if mode == 'tone':
        tone = np.sin(2 * np.pi * freq * t)
        
        # Add subtle harmonic (2nd harmonic at lower volume for warmth)
        harmonic = 0.2 * np.sin(2 * np.pi * (freq * 2) * t)
        audio = tone + harmonic
        
        # Normalize
        audio = audio / np.max(np.abs(audio))
        
        # Make Stereo (centered)
        stereo_signal = np.column_stack((audio, audio))
        
        # Envelope
        fade_len = int(3 * sample_rate)
        if fade_len < len(t) // 2:
            envelope = np.ones_like(audio)
            envelope[:fade_len] = np.linspace(0, 1, fade_len)
            envelope[-fade_len:] = np.linspace(1, 0, fade_len)
            stereo_signal[:, 0] *= envelope
            stereo_signal[:, 1] *= envelope
            
        return stereo_signal
    
    # Placeholder for 'embedded' mode
    return generate_solfeggio(freq, 'tone', duration_sec, sample_rate)

def save_audio(signal, filename, sr=44100):
    output_dir = "storage/library/neuro_layers"
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)
    sf.write(filepath, signal, sr)
    return filepath
