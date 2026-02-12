"""
REALITY ENGINE ANALYZER - MODULE 4: HARDWARE SIMULATOR
Simula la respuesta de diferentes transductores (Dynamic vs Planar).
"""

import numpy as np
from scipy import signal

def simulate_transducer(y: np.ndarray, sr: int, mode: str = "standard") -> np.ndarray:
    """
    Simulates impulse response and slew rate limiting.
    
    Modes:
    - 'standard': Cheap dynamic driver. Slow transient, heavy cone.
      Effect: High freq roll-off, slight phase smear (group delay).
    - 'planar': HiFiMAN Ananda Nano. Fast transient, flat phase.
      Effect: Pass-through (Identity) or slight air boost.
    """
    
    if mode == "planar":
        return y # Reference (Perfect transient)
        
    elif mode == "standard":
        # 1. Slew Rate Limiting (Simulate heavy cone inability to move fast)
        # Apply Low Pass Filter (Butterworth 2nd order @ 14kHz or max possible)
        cutoff = min(14000, sr * 0.45)
        sos = signal.butter(2, cutoff, 'lp', fs=sr, output='sos')
        filtered = signal.sosfilt(sos, y)
        
        # 2. Add Phase Distortion (Group Delay)
        # Allpass filter creates phase shift without amplitude change
        # Simulating crossover network or driver resonance
        b, a = signal.iirpeak(100.0, 1.0, fs=sr) # Resonance at 100Hz
        distorted = signal.lfilter(b, a, filtered)
        
        # 3. Dynamic Compression (Inertia)
        # Heavy cones compress transients
        # Not implementing full compressor, just returning filtered/smeared
        return filtered 
        
    return y
