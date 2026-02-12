"""
REALITY ENGINE - TRANCE ENGINE ORCHESTRATOR
Clase maestra que combina osciladores y perfiles para generar
la experiencia psicoacústica completa.
"""

import numpy as np
import scipy.signal as signal
import time
from src.sonic.models import SoundGenome
# Brain
from src.sonic.biofeedback import BioAdjustment, BioMonitorState
from src.sonic.oscillators import (
    harmonic_drone, 
    generate_colored_noise, 
    generate_sine_ramp,
    generate_binaural_ramp,
    generate_isochronic_pulse, # NEW
    apply_lfo_amplitude,
    stereo_pan_lfo,
    soft_clip,
    generate_complex_pad,
    generate_shimmer_pad,
    simple_reverb,
    generate_celestial_chord # New v3.2
)
from src.sonic.trance_presets import TranceProfile
from typing import Optional, List, Dict

import logging
from dataclasses import dataclass

logger = logging.getLogger("TranceEngine")

# QUICK FIX v5.0: DYNAMIC DURATION
# REMOVED: TOTAL_DURATION constant
# Now uses duration_sec parameter for proper synchronization


@dataclass
class SessionStage:
    name: str
    duration_sec: float
    carrier_start_hz: float
    carrier_end_hz: float
    beat_start_hz: float
    beat_end_hz: float
    texture_type: str = "pink"
    sub_bass_start_hz: float = 40.0
    sub_bass_end_hz: float = 40.0
    sub_bass_start_hz: float = 40.0
    sub_bass_end_hz: float = 40.0
    
    # Phase 4: The Genome
    # We replace individual params with the holistic Genome
    # But for backward compatibility we can keep them OR mapping happens in generate_trance_session
    # Ideally SessionStage holds the Genome to allow mutation per stage.
    genome: 'SoundGenome' = None


class SessionLogger:
    """
    Registra la evolución científica de la sesión.
    """
    def __init__(self):
        self.logs = []
        
    def log_step(self, timestamp, genome: SoundGenome, bio_state: Optional[BioMonitorState] = None):
        entry = {
            "t": timestamp,
            "genome": {
                "den": round(genome.density, 2),
                "bri": round(genome.brightness, 2),
                "mot": round(genome.motion, 2),
                "coh": round(genome.coherence, 2),
                "grav": round(genome.gravity, 2)
            }
        }
        if bio_state:
            entry["bio"] = {
                "hrv": bio_state.hrv_value,
                "stress": bio_state.stress_level
            }
            
        self.logs.append(entry)
        # In production this would write to CSV/JSON stream
        
class TranceGenerator:
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.session_logger = SessionLogger()
        
    def generate_trance_session(self, profile: TranceProfile, duration_sec: float, bio_override: Optional[float] = None) -> np.ndarray:
        """
        Legacy Wrapper: Convierte un TranceProfile estático en una SessionStage única.
        
        PHASE 6: BIOFEEDBACK SIMULATION
        If `bio_override` (HRV) is provided, we simulate an adaptation step before generation.
        """
        base_genome = profile.genome
        
        # 1. MUTATION (Phase 4)
        def mutate(val):
             delta = np.random.uniform(-0.03, 0.03)
             return float(np.clip(val + delta, 0.0, 1.0))
             
        current_genome = SoundGenome(
            density=mutate(base_genome.density),
            brightness=mutate(base_genome.brightness),
            motion=mutate(base_genome.motion),
            coherence=mutate(base_genome.coherence),
            gravity=mutate(base_genome.gravity)
        )
        
        # 2. BIOFEEDBACK ADJUSTMENT (Phase 6)
        # In a real streaming scenario, this happens every 10s. 
        # Here we simulate the INIT state adjustment.
        if bio_override is not None:
             # Simulate a Bio State (e.g., User is stressed -> Low HRV)
             # Baseline assumed 50ms for average human. override is current.
             mock_state = BioMonitorState(
                 timestamp=time.time(),
                 hrv_value=bio_override,
                 hrv_baseline=50.0,
                 stress_level=0.5
             )
             
             # Adjust Genome
             logger.info(f"🧠 Adapting to HRV: {bio_override}")
             current_genome = BioAdjustment.adjust_genome(current_genome, mock_state, profile.name.upper())

        # Log Initial State
        self.session_logger.log_step(time.time(), current_genome)

        # QUICK FIX v5.0: Use parameter instead of global constant
        # duration_sec is already passed as parameter, use it directly
        
        stage = SessionStage(
            name=profile.name,
            duration_sec=duration_sec,
            carrier_start_hz=profile.carrier_hz,
            carrier_end_hz=profile.carrier_hz,
            beat_start_hz=12.0, # Alpha Gate
            beat_end_hz=6.0,    # Theta Stabilized
            texture_type=profile.texture_type,
            sub_bass_start_hz=profile.sub_bass_hz,
            sub_bass_end_hz=profile.sub_bass_hz,
            genome=current_genome
        )
        return self.generate_session([stage])

    def generate_session(self, stages: List[SessionStage]) -> np.ndarray:
        """
        Genera una sesión completa concatenando múltiples etapas.
        """
        full_session = []
        
        for i, stage in enumerate(stages):
            logger.info(f"Generating Stage {i+1}: {stage.name} ({stage.duration_sec}s)")
            segment = self._generate_stage(stage)
            full_session.append(segment)
            
        # Concatenar todo
        if not full_session:
            return np.zeros((0, 2), dtype=np.float32)
            
        full_mix = np.concatenate(full_session, axis=0)
        
        # MASTERING FINAL
        # Fade In / Fade Out para evitar clicks al inicio/final de la sesión global
        fade_len = int(3.0 * self.sample_rate) # 3 segundos
        if fade_len < len(full_mix) // 2:
            # Entrada
            fade_in = np.linspace(0, 1, fade_len)
            full_mix[:fade_len, 0] *= fade_in
            full_mix[:fade_len, 1] *= fade_in
            
            # Salida
            fade_out = np.linspace(1, 0, fade_len)
            full_mix[-fade_len:, 0] *= fade_out
            full_mix[-fade_len:, 1] *= fade_out
            
        return full_mix

    def _generate_stage(self, stage: SessionStage) -> np.ndarray:
        # --- 0. GENOME DECODING (PHASE 4) ---
        # Map generic genes to specific DSP parameters
        # Si no hay genoma (legacy), usamos defaults medianos
        genome = stage.genome if stage.genome else SoundGenome()
        
        # MAPPING RULES:
        
        # 1. COHERENCE -> Harmonic Structure
        # High Coherence (0.8-1.0) = Just Intonation / Pure Ratios (1, 1.5, 2, 3)
        # Low Coherence (0.0-0.4) = Dissonant / Dense Cluster (1.0, 1.13, 1.25...)
        if genome.coherence > 0.7:
             harmonics_to_use = [1.0, 1.5, 2.0, 3.0] # Pure
        elif genome.coherence > 0.4:
            harmonics_to_use = [1.0, 1.2, 1.5, 1.8] # Complex
        else:
            harmonics_to_use = [1.0, 1.05, 1.11, 1.47] # Dissonant/Dissolving
            
        # 2. BRIGHTNESS -> Shimmer Volume & Filter
        shimmer_vol = genome.brightness * 0.5 # Max 0.5
        
        # 3. MOTION -> LFO Speed
        # 0.0 -> 0.05 Hz (Ocean)
        # 1.0 -> 0.4 Hz (Active)
        pan_rate_base = 0.05 + (genome.motion * 0.35)
        
        # 4. GRAVITY -> Sub Bass & Bed Pitch FM Depth
        sub_vol_base = 0.3 + (genome.gravity * 0.5) # 0.3 to 0.8
        
        # 5. DENSITY -> Reverb Feedback & Texture Mix
        # Low Density = High Space/Void (Paradoxically, density usually means 'clutter', 
        # but here we use User def: Low Density = Void/Dissolution = MORE REVERB/SPACE, LESS CLUTTER).
        # Actually in user spec: "Density Low: Vacuo, disolucion". "Space Low: Disolucion".
        # Let's map:
        reverb_feedback_base = 0.5 + (genome.density * 0.3) # More density = more reflections? 
        # Actually user said: "Density High: Presencia".
        # Let's map Reverb MIX inversely to density? 
        # Or Reverb IS the density? "Wall of Sound".
        # Let's map Density -> Bed/Texture Amplitude Saturation.
        
        # --- QUICK FIX v5.0: DYNAMIC DURATION VECTORS ---
        # Use stage.duration_sec to calculate samples (respects caller's duration)
        # This enables proper synchronization with voice track (20 min = 1200s)
        
        # Calculate samples based on stage duration
        n_samples = int(stage.duration_sec * self.sample_rate) 
        
        # Define norm_time explicitly
        norm_time = np.linspace(0, 1, n_samples)
        norm_t_arr = norm_time # Backward compat alias
        
        # --- QUICK FIX v5.0: DYNAMIC 3-STAGE RAMP ---
        # Ramp percentages now calculated relative to actual duration
        # For 20 min: induction = 3.33 min, return = 16.67 min
        # For 30 min: induction = 5 min, return = 25 min
        
        # Calculate induction/return time proportional to duration
        total_min = stage.duration_sec / 60.0
        induction_min = total_min / 6.0  # ~16.6% of total
        return_start_min = total_min * (5.0/6.0)  # Last ~16.6%
        
        perc_induction = induction_min / total_min
        perc_return = return_start_min / total_min
        
        beat_ramp = np.zeros(n_samples, dtype=np.float64)
        
        # Vectorized Ramp Generation
        # Stage 1: Induction
        mask_ind = norm_t_arr < perc_induction
        # f(t) = 12 - (12-6) * (t / perc_ind)
        beat_ramp[mask_ind] = 12.0 - (6.0 * (norm_t_arr[mask_ind] / perc_induction))
        
        # Stage 2: Deep State
        mask_deep = (norm_t_arr >= perc_induction) & (norm_t_arr < perc_return)
        beat_ramp[mask_deep] = 6.0
        
        # Stage 3: Return
        mask_ret = norm_t_arr >= perc_return
        # f(t) = 6 + (10-6) * ((t - perc_ret) / (1 - perc_ret))
        denom = (1.0 - perc_return)
        if denom > 0:
            beat_ramp[mask_ret] = 6.0 + (4.0 * ((norm_t_arr[mask_ret] - perc_return) / denom))
        else:
            beat_ramp[mask_ret] = 6.0 # Edge case
            
        # Calculate DEPTH INDEX based on this surgical ramp
        # Map: 12.0 Hz -> 0.2 | 6.0 Hz -> 1.0
        norm_depth = np.clip((12.0 - beat_ramp) / 6.0, 0.0, 1.0)
        depth_index = 0.2 + (0.8 * norm_depth)
        
        # ... (Sub Bass Layer 3 skipped for brevity as it depends on loop vars) ...

        # --- 1. MASTER CONTROL SIGNALS --- (Already done above)
        
        # ... [Keeping Sub Bass and Bed Logic relative to updated beat/depth] ...
        
        # --- [RE-INSERTING OMITTED LOGIC FOR CONTEXT IF NEEDED OR JUMPING] ---
        # Since I'm using replace_file_content on a block, I must be careful not to delete intermediate lines 
        # if I defined Start/End loosely. 
        # The previous code had "beat_ramp =" at line 219. 
        # I will target that block specifically.
        
        # ...
        
        # COUPLING 4: SHIMMER VALVE (Phi Climax optimized - EXPONENTIAL)
        # Using Phi (0.618) as the peak intensity point.
        # Curve: Exponential Rise to 1.0 at Phi, then Exponential Decay.
        
        phi_point = 0.618
        
        # Rising leg: exp(k * t) normalized. 
        # Let's use simple Power curve for "Exponential-like" feel without infinity issues.
        # Rise: (t / phi)^2 (Quadratic) or ^3 (Cubic/Expo feel). User asked "Exponential".
        # True Exponential: e^(5*(t-phi)) approx?
        # Let's use: 
        #   Rise: np.exp( 5 * (t - phi) ) -> at t=phi, val=1. at t=0, val=small.
        #   Fall: np.exp( -10 * (t - phi) ) -> fast decay?
        
        # Using exponent 4 for steep rise
        # Rise:
        climax_rise = np.exp(8.0 * (norm_t_arr - phi_point))
        # Fall:
        climax_fall = np.exp(-12.0 * (norm_t_arr - phi_point))
        
        climax_curve = np.where(
            norm_t_arr <= phi_point,
            climax_rise,
            climax_fall
        )
        
        # Normalize peak to 1.0 exactly if math is slightly off
        c_max = np.max(climax_curve)
        if c_max > 0: warning_silence = False; climax_curve /= c_max
        
        # --- LAYER 3: SUBGRAVE (Physical Anchor) ---
        # Needed early for Bed Modulation
        sub_base = generate_sine_ramp(
            stage.sub_bass_start_hz, stage.sub_bass_end_hz,
            stage.duration_sec, self.sample_rate
        )
        # QUICK FIX v5.0: Ensure exact n_samples length
        sub_base = sub_base[:n_samples]
        
        # --- LAYER 1: BED ARMÓNICO (Identity) ---
        style = "warm_pad" 
        if stage.texture_type == 'pink':
             # VELVET NOISE v3.0: Pink Noise + LPF 400Hz (High-Cut)
             # Use oscillator utility
             texture_raw = generate_colored_noise('pink', stage.duration_sec, self.sample_rate)
             
             # Apply LPF 400Hz
             sos_velvet = signal.butter(2, 400, 'lp', fs=self.sample_rate, output='sos')
             texture_filtered = signal.sosfilt(sos_velvet, texture_raw)
             
             # Gain reduced for background bed (-20% from 0.08 -> 0.064)
             texture_layer = texture_filtered * 0.064
        else:
            # Default texture generation (e.g., generate_colored_noise)
            texture_layer = generate_colored_noise(stage.texture_type, stage.duration_sec, self.sample_rate)
            # Apply default gain for other textures if needed, or handle later
            texture_layer *= 0.08 # Reduced from 0.1
        # QUICK FIX v5.0: Ensure exact n_samples length
        texture_layer = texture_layer[:n_samples]
        # COUPLING 2: SUB -> BED MICRO-PITCH (FM)
        # Pitch Drift = Carrier Hz + (SubWave * Depth * 0.05)
        # FM Depth Scaled by GRAVITY GENOME (Heavy = More FM/Wobble)
        
        # Generate Frequency Array for Bed
        carrier_ramp = np.linspace(stage.carrier_start_hz, stage.carrier_end_hz, n_samples)
        
        # Apply FM Modulation from Sub
        # Modulation Depth is small: 0.05 Hz deviation
        fm_mod = sub_base * 0.2 * depth_index * (0.5 + genome.gravity)
        bed_freq_mod = carrier_ramp + fm_mod
        
        # Use genome harmonics
        weighted_harmonics = [(h, 1.0/max(1, i*0.8 + 1)) for i, h in enumerate(harmonics_to_use)]
        bed_layer, _ = harmonic_drone(
            bed_freq_mod, 
            stage.duration_sec, 
            self.sample_rate, 
            harmonics=weighted_harmonics,
            stereo=True
        )

        # --- LAYER 2: ENTRAINMENT (Director) ---
        # CELESTIAL CHORD LOGIC (Maestro Spec) v3.2
        # If Carrier > 400Hz (Solfeggio/Sacred), use Triad Chord.
        # Otherwise use precise Binaural Ramp.
        
        if stage.carrier_start_hz > 400.0:
            # Use average beat for chord (assuming almost static state for high freq usually)
            avg_beat = (stage.beat_start_hz + stage.beat_end_hz) / 2.0
            binaural_pure = generate_celestial_chord(
                stage.carrier_start_hz, 
                stage.duration_sec, 
                self.sample_rate, 
                beat_hz=avg_beat
            )
            logger.info(f"✨ Generating Celestial Chord for {stage.carrier_start_hz}Hz")
        # Binaural Pulsing Layer
        binaural_pure = generate_binaural_ramp(
                stage.carrier_start_hz, stage.carrier_end_hz,
                stage.beat_start_hz, stage.beat_end_hz,
                stage.duration_sec, self.sample_rate
        )
        # QUICK FIX v5.0: Ensure exact n_samples length
        if binaural_pure.shape[0] != n_samples:
            binaural_pure = binaural_pure[:n_samples]
        
        # "Bed Pulsing": Harmonics modulated by Subeat_ramp) as Rate for LFO
        # AM Depth depends on MOTION GENOME
        am_depth = 0.1 + (genome.motion * 0.2)
        bed_pulsing, _ = apply_lfo_amplitude(bed_layer, beat_ramp, depth=am_depth, sample_rate=self.sample_rate)
        
        print(f"DEBUG: binaural_pure shape: {binaural_pure.shape}")
        print(f"DEBUG: bed_pulsing shape: {bed_pulsing.shape}")
        
        # [REMOVED v3.1] ISOCHRONIC PULSE LAYER (High Intensity FFR)
        # Reason: Generated 348Hz artifact (Harmonic).
        # Replaced with Pure Silence for this layer to ensure "Silky" 6Hz Binaural dominance.
        
        pulse_stereo = np.zeros((n_samples, 2), dtype=np.float32)
        
        entrainment_mix = (binaural_pure * 0.6) + (bed_pulsing * 0.4) + pulse_stereo
        # --- LAYER 2: TEXTURE (Environment) ---
        # Generate base noise texture
        noise_mono = generate_sine_ramp(
            stage.carrier_start_hz, stage.carrier_end_hz,
            stage.duration_sec, self.sample_rate
        )
        # QUICK FIX v5.0: Ensure exact n_samples length
        noise_mono = noise_mono[:n_samples]
        
        # Apply Genome-Driven Overtone Generation
        # DENSITY param decides richness/thickness.
        
        # Simpler: use colored noise as base
        noise_mono = generate_colored_noise(stage.texture_type, stage.duration_sec, self.sample_rate)
        # QUICK FIX v5.0: Ensure exact n_samples length
        noise_mono = noise_mono[:n_samples]
        
        # COUPLING 3: DEPTH -> TEXTURE GAIN & PAN SPEED
        # Pan Speed increases with depth AND Motion Genome
        pan_rate_array = pan_rate_base + (depth_index * 0.15)
        
        texture_stereo, _ = stereo_pan_lfo(noise_mono, rate=pan_rate_array, sample_rate=self.sample_rate)
        
        # --- LAYER 5: SHIMMER (Consciousness Valve) ---
        shimmer_layer, _ = generate_shimmer_pad(
            genome.brightness * 2000 + 2000, # Base freq (2-4kHz)
            stage.duration_sec, 
            sample_rate=self.sample_rate
        )
        # QUICK FIX v5.0: Ensure exact n_samples length
        if shimmer_layer.shape[0] != n_samples:
            shimmer_layer = shimmer_layer[:n_samples]
        
        # Create sub_stereo from sub_base
        sub_mono = sub_base
        sub_stereo = np.column_stack((sub_mono, sub_mono))
        
        # COUPLING 4: SHIMMER VALVE (Phi Climax optimized - EXPONENTIAL)
        # Using Phi (0.618) as the peak intensity point.
        # Curve: Exponential Rise to 1.0 at Phi, then Exponential Decay.
        
        phi_point = 0.618
        
        # Rising leg: exp(k * t) normalized. 
        # Rise: np.exp( 5 * (t - phi) ) -> at t=phi, val=1. at t=0, val=small.
        # Fall: np.exp( -10 * (t - phi) ) -> decay
        
        # FIX: Define norm_time alias for clarity and safety
        norm_time = norm_t_arr
        
        climax_rise = np.exp(4.0 * (norm_time - phi_point))
        climax_fall = np.exp(-8.0 * (norm_time - phi_point))
        
        climax_curve = np.where(
            norm_t_arr <= phi_point,
            climax_rise,
            climax_fall
        )
        # Check peak
        c_max = np.max(climax_curve)
        if c_max > 0: climax_curve /= c_max
        
        # Fibonacci Layering Scheduler
        # We introduce texture changes/swells at Fib minutes: 1, 2, 3, 5, 8, 13...
        # Map time to Fib events
        fib_seq = [60, 120, 180, 300, 480, 780, 1260] # seconds
        fib_mod = np.zeros(n_samples, dtype=np.float32)
        
        # Simple implementation: Add a "Swell" at each Fib marker
        # We create a composite modulation signal
        # For simplicity in NumPy without loop:
        # We assume 60 min max usually. 
        # Making a continuous function is hard vectorized. 
        # Let's rely on the Phi Climax for the main arc.
        
        valve_curve = np.clip((beat_ramp - 4.5), 0.2, 1.0)
        
        # Combine Valve (Beat based) with Climax (Time based)
        master_shimmer_env = valve_curve * (0.5 + 0.5 * climax_curve)
        
        # Apply valve + BRIGHTNESS GENOME
        shimmer_layer[:, 0] *= master_shimmer_env * shimmer_vol
        shimmer_layer[:, 1] *= master_shimmer_env * shimmer_vol
        
        # --- MIXING DESK ---
        # Gain controlled by Depth
        # BOOST v3.2: Ensure Audibility
        GAIN_BED = 0.4 + (genome.density * 0.4) # Range 0.4 - 0.8
        GAIN_SUB = sub_vol_base * 1.2 # Boost Sub
        
        # FIX: GAIN_TEXTURE is array (N,), needs (N,1) for stereo mult
        depth_col = depth_index[:, np.newaxis]
        GAIN_TEXTURE = 0.2 + (depth_col * 0.15) # Boosted texture base
        
        # Shimmer Gain already applied via vol mult
        GAIN_SHIMMER = 1.2
        
        # QUICK FIX v5.0: Ensure all arrays are exactly n_samples length
        # Truncate to avoid broadcast errors from off-by-one differences
        entrainment_mix = entrainment_mix[:n_samples]
        sub_stereo = sub_stereo[:n_samples]
        texture_stereo = texture_stereo[:n_samples]
        shimmer_layer = shimmer_layer[:n_samples]
        depth_index_trunc = depth_index[:n_samples]
        
        # QUICK FIX v5.0: Robust mixing with exact length matching
        # Ensure GAIN_TEXTURE column also matches
        gain_texture_column = GAIN_TEXTURE[:n_samples]
        
        # Build each component separately with exact length
        component1 = entrainment_mix * GAIN_BED  # Already truncated
        component2 = sub_stereo * GAIN_SUB  # Already truncated
        
        # For component3, ensure all pieces match
        min_len = min(len(texture_stereo), len(gain_texture_column), len(depth_index_trunc))
        component3 = texture_stereo[:min_len] * gain_texture_column[:min_len] * np.column_stack((depth_index_trunc[:min_len], depth_index_trunc[:min_len]))
        
        component4 = shimmer_layer * GAIN_SHIMMER  # Already truncated
        
        # Pad component3 if needed
        if len(component3) < n_samples:
            pad_len = n_samples - len(component3)
            component3 = np.vstack([component3, np.zeros((pad_len, 2))])
        
        dry_mix = component1 + component2 + component3[:n_samples] + component4
                  
        # --- LAYER 6: SPACE (Dynamic) ---
        # COUPLING 5: DYNAMIC REVERB
        # Deeper = More Reverb. 
        # Modulated by DENSITY Genome (Lower Density = More Void/Reverb in 'Void' presets usually)
        # User defined: Density Low = Void. So low density -> high reverb.
        
        base_reverb = 0.3 + ( (1.0 - genome.density) * 0.3 ) # 0.3 to 0.6 based on voidness
        avg_depth = np.mean(depth_index)
        
        reverb_mix_final = base_reverb + (avg_depth * 0.1)
        reverb_mix_final = np.clip(reverb_mix_final, 0.0, 0.8)
        
        components_to_verb = (entrainment_mix * GAIN_BED) + \
                             (texture_stereo * GAIN_TEXTURE) + \
                             (shimmer_layer * GAIN_SHIMMER)
                             
        reverbed = simple_reverb(components_to_verb, sample_rate=self.sample_rate, mix=reverb_mix_final)

        
        final_seg = reverbed + (sub_stereo * GAIN_SUB)
                    
        return soft_clip(final_seg, threshold_db=-1.0)
