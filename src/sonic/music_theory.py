"""
REALITY ENGINE - MUSIC THEORY CORE
Provides scales, intervals, and timing logic for generative melodies.
Implements the "Psychoacoustic Evolution" logic (Phase 14).
"""

import math
import random
from typing import List, Dict, Optional, Tuple

# --- SCALES & MODES ---
# Intervals in semitones from root
SCALES: Dict[str, List[int]] = {
    # Pentatonic (Safe, Universal, "Flow")
    # Root, m3, 4, 5, m7
    "pentatonic_minor": [0, 3, 5, 7, 10],
    
    # Major Pentatonic (Bright, Positive)
    # Root, 2, 3, 5, 6
    "pentatonic_major": [0, 2, 4, 7, 9],
    
    # Lydian (Ethereal, Floating, "Space")
    # Root, 2, 3, #4, 5, 6, 7 (Sharp 4 is key)
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    
    # Dorian (Jazzy, Sophisticated, Balanced)
    # Root, 2, m3, 4, 5, 6, m7
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    
    # Hirojoshi (Japanese, mystical)
    "hirajoshi": [0, 2, 3, 7, 8],
    
    # 528Hz Solfeggio Scale (Approximated intervals)
    "solfeggio": [0, 2, 4, 5, 7, 9, 11] # Just major logic applied to solfeggio roots
}

# --- TIMING ---
def get_fibonacci_sequence(n: int) -> List[int]:
    """Returns the first n Fibonacci numbers."""
    seq = [1, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq

def generate_fibonacci_intervals(duration_sec: float, min_gap: float = 2.0) -> List[float]:
    """
    Generates timepoints based on Golden Ratio distribution.
    Used to trigger melodic events organically.
    """
    # Simply using phi to determine next wait time
    phi = 1.61803398875
    events = []
    current_time = 0.0
    
    # Create a sequence of 8 events
    # Intervals: Base * phi^0, Base * phi^1... too exponential.
    # Better: Use Fibonacci numbers scaled
    fib = get_fibonacci_sequence(8)
    # Scale so sum fits roughly or just use as relative weights?
    # Strategy: Next note interval is random choice from [2, 3, 5, 8] seconds scaled down.
    
    while current_time < duration_sec:
        # Choose a Fibonacci number for the gap
        gap_seed = random.choice([2, 3, 5, 8, 13])
        gap = gap_seed * 0.5 # Scale factor (e.g. 1s, 1.5s, 2.5s)
        if gap < min_gap: gap = min_gap
        
        current_time += gap
        if current_time < duration_sec:
            events.append(current_time)
            
    return events

# --- MELODY GENERATION ---
class MelodyGenerator:
    def __init__(self, root_freq: float = 432.0, scale_name: str = "pentatonic_minor"):
        self.root_freq = root_freq
        self.scale_name = scale_name
        self.scale = SCALES.get(scale_name, SCALES["pentatonic_minor"])
        self.last_note_index = 0 # Root
        
    def get_frequency(self, note_index: int, octave_offset: int = 0) -> float:
        """
        Calculates frequency for a note in the scale.
        note_index: 0 to len(scale)-1
        """
        # Wrap index
        octave_shift = note_index // len(self.scale)
        idx = note_index % len(self.scale)
        
        semitones = self.scale[idx] + (12 * (octave_offset + octave_shift))
        
        # fn = f0 * (2)^(n/12)
        freq = self.root_freq * (2 ** (semitones / 12.0))
        return freq

    def next_note(self, mood: str = "flow") -> float:
        """
        Determines the next note frequency based on probabilistic movement.
        Avoids big jumps, prefers stepwise motion or small skips.
        """
        # Random step: -2, -1, 0, +1, +2 scale degrees
        if mood == "flow":
            steps = [-1, 1, 1, 2, -2, 0] # Bias forward
        elif mood == "calm":
            steps = [0, 0, -1, 1] # Static
        elif mood == "explore":
            steps = [-3, 3, -2, 2, 5, -5] # Wide jumps
        else:
            steps = [-1, 1]
            
        step = random.choice(steps)
        self.last_note_index += step
        
        # Constrain range (-1 octave to +2 octaves roughly)
        # Scale length ~5 notes. -5 to +10 range
        limit_low = -5
        limit_high = 10
        
        if self.last_note_index < limit_low:
            self.last_note_index += 2
        elif self.last_note_index > limit_high:
            self.last_note_index -= 2
            
        return self.get_frequency(self.last_note_index)

