"""
REALITY ENGINE - STREAMING CORE
Motor de generación de audio continuo y adaptativo (Phase 7).
Gestiona el estado global, la continuidad de fase y el loop de biofeedback.
"""

import numpy as np
import time
import logging
from dataclasses import dataclass, field
from typing import Generator, Callable, Optional
from scipy import signal # Phase 15 Requirement

from src.sonic.models import SoundGenome
from src.sonic.trance_presets import TranceProfile
from src.sonic.biofeedback import BioAdjustment, BioMonitorState
# Research
from src.sonic.reporting import ResearchLogger
from src.sonic.oscillators import (
    harmonic_drone, 
    apply_lfo_amplitude, 
    stereo_pan_lfo, 
    generate_colored_noise, 
    generate_sub_harmonic,
    simple_reverb,
    master_limiter,
    generate_colored_noise_stateful,
    generate_chord_pad,
    generate_fm_bell,
    generate_bowl_tone,
    generate_slow_attack_pad
)
from src.sonic.music_theory import MelodyGenerator, generate_fibonacci_intervals
import random

logger = logging.getLogger("StreamingEngine")

@dataclass
class StreamContext:
    """
    La 'Verdad' del sistema en un momento dado.
    Persiste entre bloques de audio.
    """
    # Acoustic State (Phases)
    phase_bed: float = 0.0
    phase_lfo_amp: float = 0.0
    phase_lfo_pan: float = 0.0
    phase_sub: float = 0.0
    
    # Texture State
    noise_state: Optional[np.ndarray] = None
    
    # Genetic State
    current_genome: SoundGenome = field(default_factory=SoundGenome)
    target_genome: SoundGenome = field(default_factory=SoundGenome)
    
    # Neuro State
    depth_index: float = 0.0
    
    # Smoothing Factors (Low-pass filter coefficient for params)
    smooth_factor: float = 0.1 # 0.1 = Slow/Organic, 0.9 = Instant/Glitchy

    # Phase 14: Melody State
    melody_next_event_time: float = 0.0
    melody_active_voice: Optional[np.ndarray] = None
    melody_voice_index: int = 0


class BioStreamEngine:
    def __init__(self, sample_rate=44100, block_size=8192):
        self.sample_rate = sample_rate
        self.block_size = block_size
        self.block_duration = block_size / sample_rate
        
    def _smooth_genome(self, ctx: StreamContext):
        """
        Interpola el genoma actual hacia el target suavemente.
        Avoids clicks/jumps in parameters.
        """
        def smooth(curr, target, factor):
            return curr + (target - curr) * factor
            
        c = ctx.current_genome
        t = ctx.target_genome
        f = ctx.smooth_factor
        
        c.density = smooth(c.density, t.density, f)
        c.brightness = smooth(c.brightness, t.brightness, f)
        c.motion = smooth(c.motion, t.motion, f)
        c.coherence = smooth(c.coherence, t.coherence, f)
        c.gravity = smooth(c.gravity, t.gravity, f)
        
    def stream_generator(self, profile: TranceProfile, bio_callback: Callable[[], float] = None, logger: Optional[ResearchLogger] = None) -> Generator[np.ndarray, None, None]:
        """
        Generador infinito de audio.
        Yields numpy arrays (stereo blocks).
        """
        # Init Context
        ctx = StreamContext()
        ctx.current_genome = profile.genome
        ctx.target_genome = profile.genome # Start congruent
        
        # State Constants
        carrier_hz = profile.carrier_hz
        beat_target = profile.beat_hz
        sub_hz = profile.sub_bass_hz
        
        start_time = time.time()
        
        while True:
            t_rel = time.time() - start_time
            hrv_val = None
            
            # 1. READ BIOFEEDBACK
            if bio_callback:
                hrv_val = bio_callback()
                if hrv_val is not None:
                     # Adapt Target Genome using Phase 6 Logic
                     fake_state = BioMonitorState(time.time(), hrv_val, 50.0, 0.5)
                     ctx.target_genome = BioAdjustment.adjust_genome(ctx.target_genome, fake_state, profile.name)

            # 2. SMOOTH PARAMETERS
            self._smooth_genome(ctx)
            g = ctx.current_genome
            
            # 3. DSP MAPPING (Real-time simplified logic from trance_engine)
            
            # Depth Calculation (Simplified for stream)
            depth_index = 0.8 
            
            # LOGGING (Research Mode)
            if logger:
                logger.log_frame(t_rel, hrv_val, depth_index, g)
            
            # --- BED GENERATION ---
            # --- BED GENERATION ---
            # Phase 12: Harmonic Focus Mode (Chords)
            if "FOCUS" in profile.name.upper():
                # Use Modal Chord Pad
                # Stateless for now as generate_chord_pad isn't refactored for phase continuity yet.
                # Ideally should be stateful but for masking it's okay.
                # Mix with 963Hz Pineal Layer (High sine)
                
                # 1. Base Chord
                chord_block = generate_chord_pad(
                    root_freq=carrier_hz, # 136.1 Hz
                    duration_sec=self.block_duration,
                    chord_type="ethereal",
                    sample_rate=self.sample_rate
                )
                
                # 2. Pineal Layer (963Hz)
                # Very subtle background sine (Reduced vol from 0.05 to 0.02)
                pineal_sine = np.sin(2 * np.pi * 963.0 * (np.arange(self.block_size) / self.sample_rate + t_rel))
                pineal_layer = np.column_stack((pineal_sine, pineal_sine)) * 0.02
                
                raw_bed = chord_block + pineal_layer
                
                # PHASE 15: OSCILLATING LOW PASS FILTER (400-1200Hz)
                # Simulating "Underwater" breathing effect
                # Rate: 0.1 Hz (10 seconds cycle)
                lpf_t = np.linspace(0, self.block_duration, self.block_size) + t_rel
                lpf_lfo = (np.sin(2 * np.pi * 0.1 * lpf_t) + 1) * 0.5 # 0..1
                cutoff_freq = 400.0 + (lpf_lfo * 800.0) # 400 to 1200 Hz
                
                # Apply Simple One-Pole Lowpass (Time-varying)
                # y[n] = y[n-1] + alpha * (x[n] - y[n-1])
                # alpha = 2 * pi * dt * fc
                # We need stateful filter. 'ctx.lpf_state'.
                
                dt = 1.0 / self.sample_rate
                alpha = 2 * np.pi * dt * cutoff_freq
                # Clamp alpha
                alpha = np.clip(alpha, 0.01, 0.9)
                
                # Vectorized Approx for time-varying alpha is hard in pure numpy without loop/scipy
                # We'll use the MEAN cutoff for this block to save CPU, 
                # or a simple stateless approximation if acceptable?
                # No, LPF must be smooth.
                # Let's use Scipy lfilter with MEAN alpha for the block.
                # 0.1Hz is slow enough that alpha change per block (0.18s) is small.
                
                mean_alpha = np.mean(alpha)
                # Transfer function H(z) = alpha / (1 - (1-alpha)z^-1)
                # a0=1, a1=-(1-alpha), b0=alpha
                b = [mean_alpha]
                a = [1.0, -(1.0 - mean_alpha)]
                
                if not hasattr(ctx, 'lpf_state'):
                    ctx.lpf_state = np.zeros(2, dtype=np.float32) # Stereo state
                
                # Apply to Left and Right
                # lfilter returns (out, zf)
                filtered_bed = np.zeros_like(raw_bed)
                
                # Channel 0
                out_0, zf_0 = signal.lfilter(b, a, raw_bed[:, 0], zi=np.array([ctx.lpf_state[0]]))
                # Channel 1
                out_1, zf_1 = signal.lfilter(b, a, raw_bed[:, 1], zi=np.array([ctx.lpf_state[1]]))
                
                filtered_bed[:, 0] = out_0
                filtered_bed[:, 1] = out_1
                
                ctx.lpf_state = np.array([zf_0[0], zf_1[0]])
                
                bed_block = filtered_bed
                next_phase_bed = ctx.phase_bed 
                
            else:
                # Standard Drone Logic
                # Coherence -> Harmonics
                if g.coherence > 0.7: harmonics = [(1.0, 1.0), (1.5, 0.5), (2.0, 0.3)]
                elif g.coherence > 0.4: harmonics = [(1.0, 1.0), (1.2, 0.4), (1.5, 0.3)]
                else: harmonics = [(1.0, 1.0), (1.05, 0.5), (1.11, 0.4)]
                
                # Gravity -> Sub FM
                fm_depth = 0.05 * g.gravity
                freq_array = np.full(self.block_size, carrier_hz + (np.sin(time.time()) * fm_depth)) # Simple wobble for now
                
                bed_block, next_phase_bed = harmonic_drone(
                    base_freq=freq_array, 
                    duration_sec=self.block_duration,
                    sample_rate=self.sample_rate,
                    harmonics=harmonics,
                    stereo=True,
                    initial_phase=ctx.phase_bed,
                    beat_hz=beat_target # Hemispheric Sync Activation
                )
            ctx.phase_bed = next_phase_bed
            
            # --- ENTRAINMENT ---
            # Motion -> AM Rate/Depth
            # Note: We use beat_target for AM rate usually.
            # Motion modifies AM Depth.
            am_depth = 0.1 + (g.motion * 0.2)
            
            # Phase 13 Fix: Kill Pumping for Focus Mode
            if "FOCUS" in profile.name.upper():
                am_depth = 0.0 # Pure Binaural (No Tremolo)
            
            bed_pulsed, next_phase_amp = apply_lfo_amplitude(
                bed_block,
                rate=beat_target, # Isochronic Beat
                depth=am_depth,
                sample_rate=self.sample_rate,
                initial_phase=ctx.phase_lfo_amp
            )
            ctx.phase_lfo_amp = next_phase_amp
            
            # --- TEXTURE ---
            # --- TEXTURE ---
            # Stateful generation to avoid discontinuities (Brown Noise clicks)
            noise_block, next_noise_state = generate_colored_noise_stateful(
                profile.texture_type, 
                self.block_duration, 
                self.sample_rate, 
                initial_state=ctx.noise_state
            )
            ctx.noise_state = next_noise_state
            
            # Pan Rate from Motion
            pan_rate = 0.05 + (g.motion * 0.3)
            texture_panned, next_phase_pan = stereo_pan_lfo(
                noise_block, 
                rate=pan_rate, 
                sample_rate=self.sample_rate, 
                initial_phase=ctx.phase_lfo_pan
            )
            ctx.phase_lfo_pan = next_phase_pan
            
            # --- SUB BASS ---
            # Stateless sine generation needs phase too if we want continuity!
            # Oops, generate_sub_harmonic in oscillators.py wasn't refactored yet.
            # Fallback: Use harmonic_drone for sub (it's essentially a sine)
            sub_block, next_phase_sub = harmonic_drone(
                base_freq=sub_hz,
                duration_sec=self.block_duration,
                sample_rate=self.sample_rate,
                harmonics=[(1.0, 1.0)],
                stereo=False,
                initial_phase=ctx.phase_sub
            )
            ctx.phase_sub = next_phase_sub
            sub_stereo = np.column_stack((sub_block, sub_block))
            
            # --- MIX ---
            vol_bed = 0.5 * g.density
            vol_tex = 0.1 + (depth_index * 0.1)
            vol_sub = 0.3 + (g.gravity * 0.5)
            
            mix = (bed_pulsed * vol_bed) + \
                  (texture_panned * vol_tex) + \
                  (sub_stereo * vol_sub)
                  
            # Reverb (Simple Reverb processes block, acts as if stateless but has decay tail...
            # Standard simple_reverb (recursive) creates clicking if state not preserved.
            # Our simple_reverb is convolution/filtfilt based usually? 
            # Checking oscillators.py: simple_reverb uses lfilter maybe?
            # Ideally Reverb should be stateful too. 
            # For this prototype we might accept reverb clicks or skip reverb on stream for now, 
            # OR wrap it better. 
            # Given complexity, we might apply reverb Dry/Wet fade per block? No that doesn't fix tail.
            # Let's Skip Reverb for the 'Minimal Architecture' unless necessary, 
            # OR assume simple_reverb is good enough for long drone pads where tails are masked.
            # Actually, `simple_reverb` implementation likely isn't stateful.
            # Let's apply a lighter logic or use very simple delays if crucial.
            # For Phase 7 validation, let's omit Reverb to ensure clean phase continuity first.
            # Reverb omitted for phase clarity in v1.0
            
            # --- SOLFEGGIO CORE (Phase 15) ---
            # Constant 528Hz (Transformation) + 852Hz (Intuition) layer at -18dB
            # -18dB is approx 0.125 amplitude
            solfeggio_t = np.arange(self.block_size) / self.sample_rate + t_rel
            # 528Hz
            s_528 = np.sin(2 * np.pi * 528.0 * solfeggio_t)
            # 852Hz
            s_852 = np.sin(2 * np.pi * 852.0 * solfeggio_t)
            
            solfeggio_mix = (s_528 + s_852) * 0.05 # Reduced to ~-26dB to be safe/subtle, -18 is quite loud for sine
            solfeggio_stereo = np.column_stack((solfeggio_mix, solfeggio_mix))
            
            mix += solfeggio_stereo

            # --- MELODY LAYER (Phase 14/15) ---
            # Checks if it's time for a new note event (Fibonacci timing)
            
            # Initialize Melody Gen on first run
            if not hasattr(ctx, 'melody_gen'):
                # Phase 15: Deep Focus Force -> Pentatonic Major
                scale = "pentatonic_minor"
                if "FOCUS" in profile.name.upper(): scale = "pentatonic_major" # Force C/G Major Pentatonic logic
                elif "EXPANSION" in profile.name.upper(): scale = "pentatonic_major"
                elif "PLASTICITY" in profile.name.upper(): scale = "dorian"
                elif "EXPLORATION" in profile.name.upper(): scale = "lydian"
                
                ctx.melody_gen = MelodyGenerator(root_freq=carrier_hz, scale_name=scale)
                ctx.melody_next_event_time = t_rel + 3.0 
                
            if t_rel >= ctx.melody_next_event_time:
                # PHASE 15: SILENCE PROBABILITY
                # 30% Note, 70% Silence
                if random.random() < 0.3:
                    # TRIGGER NOTE
                    note_freq = ctx.melody_gen.next_note(mood="flow")
                    
                    # Choose Instrument (Organic Textures)
                    choice = random.random()
                    if choice < 0.4:
                        # Glass Piano (FM Bell modified)
                        note_audio = generate_fm_bell(note_freq, 6.0, self.sample_rate, attack_sec=0.1, release_sec=4.0)
                        vol = 0.2
                    elif choice < 0.7:
                        # Tibetan Bowl (Mist Envelope)
                        note_audio = generate_bowl_tone(note_freq, 12.0, self.sample_rate, attack_sec=4.0, release_sec=8.0)
                        vol = 0.25
                    else:
                        # Ethereal String Pad (Mist Envelope)
                        note_audio = generate_slow_attack_pad(note_freq, 14.0, self.sample_rate)
                        vol = 0.2
                    
                    if not hasattr(ctx, 'active_notes'): ctx.active_notes = []
                    
                    ctx.active_notes.append({
                        "data": note_audio * vol,
                        "idx": 0
                    })
                
                # Schedule Next (Fibonacci)
                gap = random.choice([3, 5, 8, 13]) * 1.0 
                ctx.melody_next_event_time = t_rel + gap
            
            # Mix Active Notes into current block
            # FIX: Initialize as Stereo explicitly to match Mix shape
            melody_block = np.zeros((self.block_size, 2), dtype=np.float32)
            
            if hasattr(ctx, 'active_notes'):
                alive_notes = []
                for note in ctx.active_notes:
                    data = note["data"]
                    idx = note["idx"]
                    remaining = len(data) - idx
                    
                    if remaining > 0:
                        take = min(self.block_size, remaining)
                        # data is mono usually, mix to stereo?
                        chunk = data[idx : idx+take]
                        
                        # Simple Panning (Random per note? Fixed?)
                        # Let's assume centered for now or slight drift
                        if chunk.ndim == 1:
                            chunk_stereo = np.column_stack((chunk, chunk))
                        else:
                            # Verify dimension match
                            if chunk.shape[1] != 2:
                                # Fallback if data is weird
                                chunk_stereo = np.column_stack((chunk[:,0], chunk[:,0]))
                            else:
                                chunk_stereo = chunk
                                
                        melody_block[:take] += chunk_stereo
                        
                        note["idx"] += take
                        if note["idx"] < len(data):
                            alive_notes.append(note)
                ctx.active_notes = alive_notes

            mix += melody_block

            # FINAL MASTERING CHAIN (v1.1)
            # Protection against clipping with analog saturation
            final_block = master_limiter(mix, threshold_db=-1.0)
            yield final_block
