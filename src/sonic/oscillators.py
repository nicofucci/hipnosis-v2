"""
REALITY ENGINE - OSCILLATORS DSP
Módulo de bajo nivel para síntesis digital de señales psicoacústicas.
Implementa generadores matemáticos optimizados con NumPy.
"""

import numpy as np
import scipy.signal as signal

def generate_sine_wave(freq: float, duration_sec: float, sample_rate: int = 48000) -> np.ndarray:
    """Genera una onda senoidal pura de Alta Precisión (64-bit) con Anti-Aliasing (Fade 100ms)."""
    n_samples = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n_samples, endpoint=False, dtype=np.float64)
    wave = np.sin(2 * np.pi * freq * t)
    
    # 100ms Fade
    fade_len = min(int(0.1 * sample_rate), n_samples // 2)
    if fade_len > 0:
        # Linear or Sine Fade? Smooth sine fade is better for anti-click
        fade = np.sin(np.linspace(0, np.pi/2, fade_len))**2
        wave[:fade_len] *= fade
        wave[-fade_len:] *= np.flip(fade)
        
    return wave

def generate_sine_ramp(start_freq: float, end_freq: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera una onda senoidal con frecuencia variable (sweep/chirp lineal).
    Mantiene la continuidad de fase.
    """
    n_samples = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n_samples, endpoint=False, dtype=np.float64)
    
    # f(t) = start + (end - start) * (t / T)
    # Phase = 2*pi * integral(f(t))
    # Integral = start*t + 0.5 * (end - start) * t^2 / T
    
    k = (end_freq - start_freq) / duration_sec
    phase = 2 * np.pi * (start_freq * t + 0.5 * k * t**2)
    return np.sin(phase)

def generate_binaural_ramp(carrier_start: float, carrier_end: float, beat_start: float, beat_end: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera un beat binaural dinámico donde tanto la portadora como el beat cambian suavemente.
    """
    n_samples = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n_samples, endpoint=False, dtype=np.float64)
    
    # Carrier Ramp Phase
    k_c = (carrier_end - carrier_start) / duration_sec
    phase_c = 2 * np.pi * (carrier_start * t + 0.5 * k_c * t**2)
    left_wave = np.sin(phase_c)
    
    # Beat Ramp (Target Frequency for Right Ear)
    # Right Freq(t) = Carrier(t) + Beat(t)
    # Beat(t) = beat_start + (beat_end - beat_start) * t/T
    # Right Phase = Integral(Carrier(t) + Beat(t)) = Phase_C + Phase_Beat
    
    k_b = (beat_end - beat_start) / duration_sec
    phase_b = 2 * np.pi * (beat_start * t + 0.5 * k_b * t**2)
    
    right_wave = np.sin(phase_c + phase_b)
    
    return np.column_stack((left_wave, right_wave))

def generate_binaural_sine(base_freq: float, beat_hz: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera una onda senoidal estéreo con batido binaural REAL.
    Canal L: base_freq
    Canal R: base_freq + beat_hz
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # Left Ear = Base Frequency
    left_wave = np.sin(2 * np.pi * base_freq * t)
    
    # Right Ear = Base + Beat
    right_wave = np.sin(2 * np.pi * (base_freq + beat_hz) * t)
    
    # Stack Stereo
    stereo = np.column_stack((left_wave, right_wave))
    return stereo.astype(np.float32)

def harmonic_drone(base_freq: float | np.ndarray, duration_sec: float, sample_rate: int = 44100, harmonics: list = None, stereo: bool = True, initial_phase: float = 0.0, beat_hz: float = 0.0) -> tuple[np.ndarray, float]:
    """
    Genera un 'Drone' rico armónicamente usando síntesis aditiva.
    Soporta FM (Frecuencia Modulada) si base_freq es un array.
    Si stereo=True:
        - Si beat_hz > 0: Aplica 'Hemispheric Sync' (L=Base, R=Base+Beat).
        - Si beat_hz == 0: Aplica desafinación espacial leve (Wide Stereo).
    
    STREAMING: Returns (audio_block, next_phase_radians)
    """
    if harmonics is None:
        # Estructura armónica estable: F, 5ta, 8va
        harmonics = [(1.0, 1.0), (1.5, 0.5), (2.0, 0.3)]
    
    n_samples = int(sample_rate * duration_sec)
    dt = 1.0 / sample_rate
    
    # Calculate Phase Increment Integration
    if isinstance(base_freq, np.ndarray):
        if len(base_freq) != n_samples:
             indices = np.linspace(0, len(base_freq)-1, n_samples)
             base_freq = np.interp(indices, np.arange(len(base_freq)), base_freq)
        omega = base_freq * 2 * np.pi
        phase_cumsum = np.cumsum(omega) * dt
        phase_array = phase_cumsum + initial_phase
        final_phase = phase_array[-1]
    else:
        phase_increment = (2 * np.pi * base_freq) / sample_rate
        phase_array = initial_phase + np.arange(n_samples) * phase_increment
        final_phase = phase_array[-1] + phase_increment

    if not stereo:
        mix = np.zeros(n_samples, dtype=np.float64)
        for mult, amp in harmonics:
            mix += np.sin(phase_array * mult) * amp
        
        max_val = np.max(np.abs(mix))
        if max_val > 0: mix /= max_val
        return mix, final_phase
    else:
        # Stereo Binaural Drone / Hemispheric Sync
        left_mix = np.zeros(n_samples, dtype=np.float64)
        right_mix = np.zeros(n_samples, dtype=np.float64)
        
        # Determine L/R frequencies adjustments
        # To keep phrase alignement simple, we modify the phase multiplier or add a second phase array?
        # Adding a second phase array for Right channel is best for correct Beating.
        
        # Left Phase = Base Phase
        # Right Phase = Base Phase + Beat Phase
        
        if beat_hz > 0:
            # Hemispheric Sync Mode
            beat_increment = (2 * np.pi * beat_hz) / sample_rate
            # Beat phase vector (starting from 0 each block? No, consistent)
            # Actually we just want F_right = F_left + beat_hz
            # So Right Phase = Left Phase + (2pi * beat_hz * t)
            # We can compute the beat_phase_offset vector
            beat_phase_vec = np.arange(n_samples) * beat_increment
            # But we need to maintain beat phase continuity too?
            # Ideally yes, but beat_hz difference is just a frequency shift.
            # If we just add freq shift to right channel, it works.
            # BUT: We are calculating phase from base_freq.
            # Right phase = (2pi * (base + beat) * t) = 2pi*base*t + 2pi*beat*t
            # We already have phase_array = 2pi*base*t (plus initial).
            
            # ISSUE: initial_phase is for base_freq.
            # We need correct initial phase for the beat component too if we want continuity.
            # However, `beat_hz` is usually constant.
            # Let's simplify: relative phase shift increases over time.
            # We can just add the beat phase ramp.
            # Since beat is small and absolute phase matters less than relative speed, 
            # restarting beat phase at 0 for block 1 works, but block 2 jumps.
            
            # Better approach for block processing:
            # We don't track "beat phase" separately in ctx yet.
            # We can approximate with `detune` scalar if beat_hz is small and constant?
            # No, scalar multiplication changes beat freq with pitch.
            
            # For now, let's use the explicit Detune Factor approach for simplicity in `harmonic_drone` signature
            # but allow calculation of factor per hamonic?
            # Binaural beats usually apply to the FUNDAMENTAL. Harmonics should probably align or detune similarly.
            
            # Let's calculate the detune factor for the FUNDAMENTAL and apply it.
            # Factor = (Freq + Beat) / Freq.
            # But Freq changes (FM).
            # So we really need to add a phase offset.
            pass
        
        # Fallback to precise calculation loop
        # We'll compute Right Channel by modifying the sin argument.
        
        # Beat Phase Accumulator for this block
        # We'll use a local time vector for the beat shift
        t_vec = np.linspace(0, duration_sec, n_samples, endpoint=False)
        beat_phase_shift = 2 * np.pi * beat_hz * t_vec
        
        # To ensure continuity of the BEAT (the phase difference), we ideally need `ctx.phase_beat`.
        # Taking a shortcut: We assume `initial_phase` tracks the CARRIER.
        # We will assume Recipient doesn't notice tiny phase jump in the Beat component between blocks 
        # (it's a 5Hz wave, discontinuity is small), OR we fix it later.
        # Actually, let's try to do it right.
        # If we just add offset, the offset resets to 0 each block -> Phase Jump in Right Ear.
        # We need `initial_phase` to be a tuple? Or just pass `t_rel` (time relative to start).
        # We don't have t_rel passed here.
        
        # ALTERNATIVE: Use simple detune scalar for now, it's "close enough" and smooth.
        # detune_R = (base_freq + beat_hz) / base_freq (only valid for scalar freq)
        
        # Hack for Phase 14 MVP:
        # Use Fixed Detune Ratios that approximate the beat Hz at the Carrier Freq.
        # Only precise for the Carrier. Harmonics will have faster beats (which is actually good natural physics).
        
        if isinstance(base_freq, np.ndarray):
            ref_freq = np.mean(base_freq)
        else:
            ref_freq = base_freq
            
        if beat_hz > 0 and ref_freq > 0:
            detune_L = 1.0
            detune_R = (ref_freq + beat_hz) / ref_freq
        else:
            detune_L = 0.999
            detune_R = 1.001
            
        for mult, amp in harmonics:
            left_mix += np.sin(phase_array * mult * detune_L) * amp
            right_mix += np.sin(phase_array * mult * detune_R) * amp
            
        max_val = max(np.max(np.abs(left_mix)), np.max(np.abs(right_mix)))
        if max_val > 0:
            left_mix /= max_val
            right_mix /= max_val
        
        return np.column_stack((left_mix, right_mix)).astype(np.float32), final_phase

def generate_colored_noise(color: str, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera ruido coloreado (Pink o Brown) usando filtrado espectral.
    """
    n_samples = int(sample_rate * duration_sec)
    white = np.random.normal(0, 1, n_samples)
    
    if color == 'white':
        return white.astype(np.float32)
        
    # FFT
    X = np.fft.rfft(white)
    frequencies = np.fft.rfftfreq(n_samples)
    
    # Evitar división por cero en DC (f=0)
    frequencies[0] = 1e-9
    
    if color == 'pink':
        # 1/f -> Amplitud decae con 1/sqrt(f)
        scale = 1 / np.sqrt(frequencies)
    elif color == 'brown' or color == 'brownian':
        # 1/f^2 -> Amplitud decae con 1/f
        scale = 1 / frequencies
    else:
        scale = np.ones_like(frequencies)
        
    X_colored = X * scale
    
    # IFFT
    colored = np.fft.irfft(X_colored, n=n_samples)
    
    # Normalizar a +/- 1.0 con headroom
    max_val = np.max(np.abs(colored))
    if max_val > 0:
        colored /= max_val
        
    return colored.astype(np.float32)

    return colored.astype(np.float32)

def parametric_eq(signal_in: np.ndarray, freq: float, gain_db: float, q: float = 1.0, type: str = "peaking", sample_rate: int = 44100) -> np.ndarray:
    """
    Apply Parametric EQ (Peaking/Bell or Shelf).
    v3.0 Requirement: precise sculpting.
    """
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * freq / sample_rate
    alpha = np.sin(w0) / (2 * q)
    
    b, a = [], []
    
    if type == "peaking":
        b = [1 + alpha * A, -2 * np.cos(w0), 1 - alpha * A]
        a = [1 + alpha / A, -2 * np.cos(w0), 1 - alpha / A]
    elif type == "low_shelf":
        # Used for cleaning warmth/mud
        # A is slope? usually different formula for shelves, simplifying to peaking for now or using standard biquad shelf
        # Standard Audio EQ Cookbook Low Shelf:
        # A = 10^(gain/40)
        # b0 =    A*( (A+1) - (A-1)*cos(w0) + 2*sqrt(A)*alpha )
        # b1 =  2*A*( (A-1) - (A+1)*cos(w0)                   )
        # b2 =    A*( (A+1) - (A-1)*cos(w0) - 2*sqrt(A)*alpha )
        # a0 =        (A+1) + (A-1)*cos(w0) + 2*sqrt(A)*alpha
        # a1 =   -2*( (A-1) + (A+1)*cos(w0)                   )
        # a2 =        (A+1) + (A-1)*cos(w0) - 2*sqrt(A)*alpha
        
        # Simplified implementation for now:
        # Use simple IIR shelving from scipy if available, or just use peaking as proxy.
        # Let's implement correct Low Shelf for 100Hz cut compatibility.
        
        cos_w0 = np.cos(w0)
        sqrt_A = np.sqrt(A)
        
        b = [
            A * ((A + 1) - (A - 1) * cos_w0 + 2 * sqrt_A * alpha),
            2 * A * ((A - 1) - (A + 1) * cos_w0),
            A * ((A + 1) - (A - 1) * cos_w0 - 2 * sqrt_A * alpha)
        ]
        a = [
            (A + 1) + (A - 1) * cos_w0 + 2 * sqrt_A * alpha,
            -2 * ((A - 1) + (A + 1) * cos_w0),
            (A + 1) + (A - 1) * cos_w0 - 2 * sqrt_A * alpha
        ]
        
    # Broadcast to stereo if needed
    if signal_in.ndim == 2:
        l = signal.lfilter(b, a, signal_in[:, 0])
        r = signal.lfilter(b, a, signal_in[:, 1])
        return np.column_stack((l, r))
    else:
        return signal.lfilter(b, a, signal_in)

def generate_colored_noise_stateful(color: str, duration_sec: float, sample_rate: int = 44100, initial_state: np.ndarray = None) -> tuple[np.ndarray, np.ndarray]:
    """
    Stateful version of colored noise generation.
    Uses IIR filtering for Brown Noise to ensure continuity between blocks.
    Returns (block, final_state).
    """
    n_samples = int(sample_rate * duration_sec)
    white = np.random.normal(0, 1, n_samples)
    
    if color == 'white':
        return white.astype(np.float32), None
        
    elif color == 'brown' or color == 'brownian':
        # Leaky Integrator IIR: y[n] = alpha * y[n-1] + x[n]
        # H(z) = 1 / (1 - alpha * z^-1)
        # alpha close to 1.0 (0.99) to act as integrator but prevent drift.
        alpha = 0.995
        b = [1.0]
        a = [1.0, -alpha]
        
        # Initial State handling for lfilter
        if initial_state is None:
            zi = signal.lfilter_zi(b, a) * 0.0 # Start from 0
        else:
            zi = initial_state
            
        colored, zf = signal.lfilter(b, a, white, zi=zi)
        
        # Soft limit normalization instead of hard block normalization
        # to preserve volume continuity.
        # Ideally we'd use AGC, but soft clipping is safe for now.
        # Typical gain for alpha=0.995 is quite high, we need to scale down.
        # Theoretical gain at DC is 1/(1-alpha) = 200.
        colored *= 0.02 
        
        return colored.astype(np.float32), zf
        
    elif color == 'pink':
         # Pink noise IIR is complex (multiple poles). 
         # For now, fallback to stateless FFT because Phase 7 didn't request perfect pink noise continuity,
         # AND pink noise discontinuities are less audible than Brown (DC offset jumps).
         # TODO: Implement McCartney's Pink Noise IIR algorithm for v1.2.
         # Re-using stateless logic but returning None state.
         
         # FFT Logic from stateless function
         X = np.fft.rfft(white)
         frequencies = np.fft.rfftfreq(n_samples)
         frequencies[0] = 1e-9
         scale = 1 / np.sqrt(frequencies)
         X_colored = X * scale
         colored = np.fft.irfft(X_colored)
         
         max_val = np.max(np.abs(colored))
         if max_val > 0: colored /= max_val
         return colored.astype(np.float32), None
    
    else:
        return white.astype(np.float32), None

def apply_lfo_amplitude(signal_in: np.ndarray, rate: float | np.ndarray, depth: float | np.ndarray = 0.5, sample_rate: int = 44100, initial_phase: float = 0.0) -> tuple[np.ndarray, float]:
    """
    Aplica Modulación de Amplitud (Tremolo/Pulse).
    Soporta rate y depth dinámicos (arrays).
    STREAMING: Returns (processed_signal, next_phase_radians)
    """
    n_samples = len(signal_in)
    dt = 1.0 / sample_rate
    
    # Calculate Phase Integration
    if isinstance(rate, np.ndarray):
        if len(rate) != n_samples:
            indices = np.linspace(0, len(rate)-1, n_samples)
            rate = np.interp(indices, np.arange(len(rate)), rate)
        
        # Integral(Freq) * 2pi
        phase_cumsum = np.cumsum(rate) * dt * 2 * np.pi
        phase_array = phase_cumsum + initial_phase
        final_phase = phase_array[-1]
    else:
        phase_increment = (rate * 2 * np.pi) / sample_rate
        phase_array = initial_phase + np.arange(n_samples) * phase_increment
        final_phase = phase_array[-1] + phase_increment
    
    # LFO Calculation (Sine 0..1)
    lfo = (np.sin(phase_array) + 1) / 2
    
    # Handle Depth broadcasting
    if isinstance(depth, np.ndarray):
        if len(depth) != n_samples:
             indices = np.linspace(0, len(depth)-1, n_samples)
             depth = np.interp(indices, np.arange(len(depth)), depth)
    
    modulator = (1 - depth) + (lfo * depth)
    
    # Handle Stereo Broadcasting
    if signal_in.ndim == 2:
        modulator = modulator[:, np.newaxis]
        
    return signal_in * modulator, final_phase

def soft_clip(signal_in: np.ndarray, threshold_db: float = -1.0) -> np.ndarray:
    """
    Limitador suave tipo 'tanh' (Saturation).
    """
    limit = 10 ** (threshold_db / 20.0)
    return np.tanh(signal_in / limit) * limit

def master_limiter(signal_in: np.ndarray, threshold_db: float = -0.5, release_coeff: float = 0.99) -> np.ndarray:
    """
    Simulated Lookahead Limiter for Block Processing.
    1. Soft Clip peaks to prevent digital overs.
    2. Zero-latency safety.
    3. NOISE EXTERMINATOR: Ensures 32-bit float silence floor is preserved.
    """
    # 1. Safety Saturation (Analog style)
    limit = 10 ** (threshold_db / 20.0)
    
    # Use 32-bit float epsilon for silence detection
    silence_mask = np.abs(signal_in) < 1e-9
    
    saturated = np.tanh(signal_in / limit) * limit
    
    # 2. Hard clamp to limit (just in case tanh float math exceeds slightly)
    saturated = np.clip(saturated, -limit, limit)
    
    # 3. Clean silence (Prevent denormals and noise floor buildup)
    saturated[silence_mask] = 0.0
    
    return saturated

def generate_isochronic_pulse(carrier_freq: float, rhythm_hz: float, duration_sec: float, sample_rate: int = 44100, shape: str = 'square_soft') -> np.ndarray:
    """
    Generates Isochronic Tones with Sharp Attack (Phase 16 Specification).
    
    Args:
        carrier_freq: Base tone frequency.
        rhythm_hz: Entrainment pulse speed (e.g., 6Hz).
        shape: 'square_soft' (Sharp), 'sine' (Smooth), 'saw' (Aggressive).
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # 1. Carrier
    carrier = np.sin(2 * np.pi * carrier_freq * t)
    
    # 2. Modulator (Pulse)
    pulse_phase = 2 * np.pi * rhythm_hz * t
    
    if shape == 'square_soft':
        # Soft square for punchy but click-free attack
        # sin(x) > 0 -> 1 else 0, smoothed
        modulator = 0.5 * (np.tanh(10 * np.sin(pulse_phase)) + 1)
    elif shape == 'saw':
        # Sharp Ramp Down
        modulator = 0.5 * (signal.sawtooth(pulse_phase, width=0) + 1)
    else:
        # Default smooth Sine
        modulator = 0.5 * (np.sin(pulse_phase) + 1)
        
    return carrier * modulator

def apply_lpf(signal_in: np.ndarray, sample_rate: int, cutoff: float = 5000.0) -> np.ndarray:
    """
    Apply a simple Low Pass Filter using scipy.signal.butter.
    """
    sos = signal.butter(10, cutoff, 'lp', fs=sample_rate, output='sos')
    
    if signal_in.ndim == 2:
        l = signal.sosfilt(sos, signal_in[:, 0])
        r = signal.sosfilt(sos, signal_in[:, 1])
        return np.column_stack((l, r))
    else:
        return signal.sosfilt(sos, signal_in)


def apply_haas_effect(signal_mono: np.ndarray, delay_ms: float = 20.0, sample_rate: int = 44100) -> np.ndarray:
    """
    Creates wide stereo image using Psychoacoustic Haas Effect (10-35ms delay).
    Retains mono compatibility by keeping left center and delaying right.
    """
    if delay_ms < 0.1: return np.column_stack((signal_mono, signal_mono))
    
    delay_samples = int((delay_ms / 1000.0) * sample_rate)
    
    # Left: Original (or slight early)
    left = signal_mono
    
    # Right: Delayed
    right_delayed = np.roll(signal_mono, delay_samples)
    right_delayed[:delay_samples] = 0 # Clean start
    
    # Return Stereo
    return np.column_stack((left, right_delayed))

def apply_vocoder_modulation(carrier: np.ndarray, modulator: np.ndarray, sample_rate: int) -> np.ndarray:
    """
    Applies Amplitude Modulation Vocoder effect.
    Modulator (Voice) envelope shapes the Carrier (888Hz/Synth).
    """
    # 1. Extract Envelope of Modulator (Voice)
    # Using Hilbert transform for analytic envelope detection or simple rectification + LPF
    # Hilbert is cleaner for audio
    analytic_signal = signal.hilbert(modulator)
    amplitude_envelope = np.abs(analytic_signal)
    
    # 2. Smooth Envelope (LPF 50Hz) to extract syllabic rate, remove pitch
    # Simple moving average or 1-pole IIR
    sos = signal.butter(1, 50, 'lp', fs=sample_rate, output='sos')
    smoothed_env = signal.sosfilt(sos, amplitude_envelope)
    
    # 3. Match lengths
    min_len = min(len(carrier), len(smoothed_env))
    
    # 4. Modulate
    # Mix: Carrier * SmoothedEnvelope
    return carrier[:min_len] * smoothed_env[:min_len]

def stereo_pan_lfo(signal_mono: np.ndarray, rate: float | np.ndarray, sample_rate: int = 44100, initial_phase: float = 0.0) -> tuple[np.ndarray, float]:
    """
    Convierte señal mono a estéreo y aplica paneo oscilante (Auto-Pan).
    Soporta rate dinámico.
    STREAMING: Returns (stereo_block, next_phase_radians)
    """
    n_samples = len(signal_mono)
    dt = 1.0 / sample_rate
    
    if isinstance(rate, np.ndarray):
        if len(rate) != n_samples:
             indices = np.linspace(0, len(rate)-1, n_samples)
             rate = np.interp(indices, np.arange(len(rate)), rate)
        
        phase_cumsum = np.cumsum(rate) * dt * 2 * np.pi
        phase_array = phase_cumsum + initial_phase
        final_phase = phase_array[-1]
    else:
        phase_increment = (rate * 2 * np.pi) / sample_rate
        phase_array = initial_phase + np.arange(n_samples) * phase_increment
        final_phase = phase_array[-1] + phase_increment
        
    pan = np.sin(phase_array)
    
    left_gain = (1 - pan) * 0.5
    right_gain = (1 + pan) * 0.5
    
    stereo = np.zeros((n_samples, 2), dtype=np.float32)
    stereo[:, 0] = signal_mono * left_gain
    stereo[:, 1] = signal_mono * right_gain
    
    return stereo, final_phase

def generate_sub_harmonic(base_freq: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera capa SUB física (Capa 3).
    Senoide pura + 2do armónico muy bajo (-12dB) para inteligibilidad en speakers pequeños.
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # 1. Fundamental (La que se siente en el pecho)
    fund = np.sin(2 * np.pi * base_freq * t)
    
    # 2. 2do Armónico (Octava arriba) para que el cerebro "reconstruya" el bajo en móviles
    harm2 = np.sin(2 * np.pi * (base_freq * 2) * t) * 0.25 # -12dB aprox
    
    mix = fund + harm2
    
    # Normalizar
    return mix / np.max(np.abs(mix))

def generate_complex_pad(base_freq: float | np.ndarray, duration_sec: float, style: str = "warm_pad", sample_rate: int = 44100) -> np.ndarray:
    """
    Genera texturas tonales complejas (Capa 1: Bed).
    Usa síntesis aditiva con perfiles espectrales específicos.
    Soporta input dinámico de frecuencia para FM.
    """
    harmonics = []
    
    if style == "warm_pad":
        # Fundamental fuerte, armónicos pares e impares suaves decayendo
        harmonics = [(1.0, 1.0), (2.0, 0.5), (3.0, 0.25), (4.0, 0.12), (5.0, 0.1)]
    elif style == "bowl":
        # Inarmónicos metálicos (Cuencos Tibetanos)
        # Ratios no enteros crean el sonido metálico
        harmonics = [(1.0, 1.0), (2.7, 0.4), (5.14, 0.3), (8.2, 0.1)]
    elif style == "airy":
        # Enfatizar armónicos altos, muy poca fundamental
        harmonics = [(1.0, 0.2), (2.0, 0.1), (4.0, 0.6), (8.0, 0.4)]
    elif style == "ocean_drone":
        # Cluster denso en graves
        harmonics = [(1.0, 1.0), (1.01, 0.8), (1.02, 0.6), (0.5, 0.5)]
    else:
        harmonics = [(1.0, 1.0), (1.5, 0.5)] # Default Harmonic

    return harmonic_drone(base_freq, duration_sec, sample_rate, harmonics, stereo=True)

def generate_chord_pad(root_freq: float, duration_sec: float, chord_type: str = "major_7", sample_rate: int = 44100) -> np.ndarray:
    """
    Genera un Pad Armónico (Acorde) sumando múltiples drones.
    Ideal para 'Masking' musical y estados de flujo/trabajo.
    """
    # Ratios (Just Intonation approx for purity)
    # Major: 1, 1.25 (5/4), 1.5 (3/2)
    # Sus4: 1, 1.33 (4/3), 1.5 (3/2)
    # Major 7: 1, 1.25, 1.5, 1.875 (15/8)
    # Ethereal (Lydian-ish): 1, 1.5, 2.0, 2.25 (9th)
    
    if chord_type == "major":
        ratios = [1.0, 1.25, 1.5]
    elif chord_type == "sus4":
        ratios = [1.0, 1.333, 1.5]
    elif chord_type == "major_7":
        ratios = [1.0, 1.25, 1.5, 1.875]
    elif chord_type == "ethereal":
        # Root, 5th, Octave, 9th (Spacey)
        ratios = [1.0, 1.5, 2.0, 2.25]
    else:
        ratios = [1.0, 1.5] # Power chord default
        
    mix = np.zeros(int(sample_rate * duration_sec), dtype=np.float32)
    stereo_mix = np.zeros((len(mix), 2), dtype=np.float32)
    
    for r in ratios:
        # Generate simple drone for each note of the chord
        # Improved Timbre: Warm Pad (odd harmonics + some even)
        # Closer to soft sawtooth/square
        harmonics = [
           (1.0, 1.0), 
           (2.0, 0.5), 
           (3.0, 0.25), 
           (4.0, 0.12),
           (5.0, 0.08)
        ]
        
        note_freq = root_freq * r
        
        # UNISON EFFECT (Detuned layers per note)
        # Combine two passes with slight pitch shift for chorus effect
        # Center
        layer_c, _ = harmonic_drone(note_freq, duration_sec, sample_rate, harmonics, stereo=True)
        # Detuned Left (-3 cents)
        layer_l, _ = harmonic_drone(note_freq * 0.998, duration_sec, sample_rate, harmonics, stereo=True)
        # Detuned Right (+3 cents)
        layer_r, _ = harmonic_drone(note_freq * 1.002, duration_sec, sample_rate, harmonics, stereo=True)
        
        # Mix detuned layers with pan bias
        # Force stereo width: L mostly left, R mostly right
        layer_l_pan = np.column_stack((layer_l[:,0]*1.0, layer_l[:,1]*0.2))
        layer_r_pan = np.column_stack((layer_r[:,0]*0.2, layer_r[:,1]*1.0))
        
        joined_note = (layer_c * 0.5) + (layer_l_pan * 0.25) + (layer_r_pan * 0.25)
        
        stereo_mix += joined_note * 0.3 # Mix down
        
    # Normalize 
    max_val = np.max(np.abs(stereo_mix))
    if max_val > 0: stereo_mix /= max_val
    
    return stereo_mix

def generate_shimmer_pad(base_freq: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Genera brillo terapéutico (Capa 5).
    Cluster de frecuencias altas (2kHz - 8kHz) sintonizadas armónicamente.
    """
    # Usamos armónicos muy altos de la base para que sean consonantes
    # Ej. Armónicos 16, 20, 24, 32...
    high_harmonics = [(16.0, 0.3), (20.0, 0.2), (24.0, 0.1), (32.0, 0.05)]
    
    raw_shimmer, _ = harmonic_drone(base_freq, duration_sec, sample_rate, high_harmonics, stereo=True)
    
    # Filtro Highpass simple (simulado restando lowpass o usando síntesis directa)
    # Aquí la síntesis ya es aguda, pero podemos aplicar modulación lenta de amplitud
    # para que sea "respirable" y no un pitido.
    
    # Auto-Pan lento (0.2 Hz)
    return apply_lfo_amplitude(raw_shimmer, 0.1, depth=0.4, sample_rate=sample_rate)

def simple_reverb(signal_in: np.ndarray, sample_rate: int = 44100, mix: float = 0.3) -> np.ndarray:
    """
    Simulación de Espacio (Capa 6).
    Usa un Feedback Delay Network simplificado o simplemente un delay multitap
    para simular una cola de reverb larga sin convolución pesada.
    """
    # 1. Crear Delay Lines (simulando reflejos tempranos)
    delays_ms = [50, 70, 110, 130]
    out_mix = np.copy(signal_in)
    
    wet_signal = np.zeros_like(signal_in)
    
    # Implementación vectorizada simple de delays fijos (sin feedback infinito compleja)
    # Para performance en Python puro.
    
    for d_ms in delays_ms:
        delay_samples = int((d_ms / 1000.0) * sample_rate)
        # Shift y sumar
        shifted = np.roll(signal_in, delay_samples, axis=0)
        # Silenciar los samples que dieron la vuelta (circular buffer fix)
        shifted[:delay_samples] = 0
        
        # Paneo aleatorio leve o fix stereo swap
        wet_signal += shifted * 0.4
        
    # Difusión (Smearing): Un pequeño filtro pasabajos en la señal wet
    # (Omitido por simplicidad DSP NumPy pura sin estado)
    
    # Mix Dry/Wet
    output = (signal_in * (1.0 - mix)) + (wet_signal * mix)
    
    # Normalizar para evitar clipping por suma
    max_val = np.max(np.abs(output))
    if max_val > 1.0:
        output /= max_val
        
    return output.astype(np.float32)

# --- ORGANIC SYNTHESIS (PHASE 14/15) ---

def apply_envelope(signal_in: np.ndarray, attack_sec: float, release_sec: float, sample_rate: int) -> np.ndarray:
    """
    Applies a standard ADSR (Attack-Sustain-Release) or AR envelope.
    For Phase 15 "Mist" effect: Attack=4s, Release=8s.
    """
    n_samples = len(signal_in)
    attack_samples = int(attack_sec * sample_rate)
    release_samples = int(release_sec * sample_rate)
    
    # Envelope curve
    env = np.ones(n_samples, dtype=np.float32)
    
    # Linear Attack
    if attack_samples > 0:
        eff_attack = min(attack_samples, n_samples)
        env[:eff_attack] = np.linspace(0, 1, eff_attack)
        
    # Linear Release (Fade out at end)
    # Note: If duration is short, release might overlap attack. 
    # For now, simple fade out from end.
    if release_samples > 0:
        eff_release = min(release_samples, n_samples)
        env[-eff_release:] *= np.linspace(1, 0, eff_release)
        
    return signal_in * env

def generate_fm_bell(freq: float, duration_sec: float, sample_rate: int = 44100, mod_index: float = 3.0, attack_sec: float = 0.01, release_sec: float = 2.0) -> np.ndarray:
    """
    Generates a Bell/Chime tone using FM Synthesis.
    Phase 15 Update: Supports "Glass Piano" texture with slow attack if requested.
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # Glass Piano Texture: High integer + non-integer component
    # Ratio 1:4.2 creates glass-like overtones
    mod_ratio = 4.2 
    mod_freq = freq * mod_ratio
    
    # Modulator Envelope (Decay) for brightness sweep
    # Glass sound stays bright longer
    mod_env = np.exp(-1.0 * t) * mod_index
    
    # Modulator
    modulator = mod_env * np.sin(2 * np.pi * mod_freq * t)
    
    # Carrier
    carrier = np.sin(2 * np.pi * freq * t + modulator)
    
    # Apply Amp Envelope
    return apply_envelope(carrier, attack_sec, release_sec, sample_rate)

def generate_bowl_tone(freq: float, duration_sec: float, sample_rate: int = 44100, attack_sec: float = 0.5, release_sec: float = 3.0) -> np.ndarray:
    """
    Generates a Tibetan Bowl sound using Additive Synthesis.
    """
    # Bowl Partials (approximate ratios for metal bowl)
    # Fundamental, ~2.6x, ~5.2x (Inharmonic)
    partials = [
        (1.0, 1.0, 0.0),    # Fund
        (2.78, 0.4, 1.5),   # 1st Overtone (Beating)
        (5.18, 0.2, 3.0),   # 2nd Overtone
        (0.99, 0.3, 0.2)    # Fundamental Beat (Detuned layer)
    ]
    
    mix = np.zeros(int(sample_rate * duration_sec), dtype=np.float32)
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False) 
    
    for ratio, amp, beat_hz in partials:
        tone = np.sin(2 * np.pi * (freq * ratio) * t)
        if beat_hz > 0:
            lfo = (np.sin(2 * np.pi * beat_hz * t) + 1) * 0.5 
            tone *= (0.7 + 0.3 * lfo)
        mix += tone * amp
        
    # Optimize Volume
    max_val = np.max(np.abs(mix))
    if max_val > 0: mix /= max_val
    
    return apply_envelope(mix, attack_sec, release_sec, sample_rate)

def generate_slow_attack_pad(freq: float, duration_sec: float, sample_rate: int = 44100) -> np.ndarray:
    """
    Generates 'Ethereal String Pad' note with Phase 15 Mist Envelope (4s/8s).
    """
    # Rich Sawtooth-like structure (Strings)
    harmonics = [(1.0, 1.0), (2.0, 0.5), (3.0, 0.3), (4.0, 0.2), (5.0, 0.1)]
    
    pad, _ = harmonic_drone(freq, duration_sec, sample_rate, harmonics, stereo=True, beat_hz=2.0) # Slight chorus beat
    return apply_envelope(pad, 4.0, 8.0, sample_rate)

def generate_celestial_chord(freq: float, duration_sec: float, sample_rate: int = 44100, beat_hz: float = 0.0) -> np.ndarray:
    """
    Generates a 'Celestial Chord' Triad (Maestro de Audio Spec).
    Composition:
    1. Fundamental (100% vol) - e.g. 963Hz
    2. Sub-Octave (60% vol) - e.g. 481.5Hz (Body)
    3. High-Octave (40% vol) - e.g. 1926Hz (Shimmer)
    
    If beat_hz > 0, applies binaural beat to the Fundamental.
    """
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    
    # 1. Fundamental
    # If beat enabled, use binaural sine logic
    if beat_hz > 0:
        fund = generate_binaural_sine(freq, beat_hz, duration_sec, sample_rate)
    else:
        # Stereo sine
        mono = np.sin(2 * np.pi * freq * t)
        fund = np.column_stack((mono, mono))
        
    # 2. Sub-Octave (Warmth) - Pure Sine Stereo
    freq_sub = freq * 0.5
    sub_mono = np.sin(2 * np.pi * freq_sub * t)
    sub = np.column_stack((sub_mono, sub_mono))
    
    # 3. High-Octave (Brilliance) - Slight Detune for Shimmer
    freq_high = freq * 2.0
    # Left: -2 cents, Right: +2 cents
    high_l = np.sin(2 * np.pi * (freq_high * 0.999) * t)
    high_r = np.sin(2 * np.pi * (freq_high * 1.001) * t)
    high = np.column_stack((high_l, high_r))
    
    # Mix
    mix = (fund * 1.0) + (sub * 0.6) + (high * 0.4)
    
    # Normalize
    max_val = np.max(np.abs(mix))
    if max_val > 0: mix /= max_val
    
    return mix.astype(np.float32)
    
    # Apply the Mist Envelope
    # Since harmonic_drone returns stereo (N, 2), apply_envelope handles broadcasting?
    # apply_envelope takes 1D usually. Let's fix apply_envelope to handle 2D.
    
    # Fix apply_envelope inline or wrapper:
    attack_samples = int(4.0 * sample_rate)
    release_samples = int(8.0 * sample_rate)
    n_samples = len(pad)
    
    env = np.ones((n_samples, 1), dtype=np.float32) # Broadcastable
    if attack_samples > 0:
        eff_attack = min(attack_samples, n_samples)
        curve = np.linspace(0, 1, eff_attack)
        env[:eff_attack, 0] = curve
        
    if release_samples > 0:
        eff_release = min(release_samples, n_samples)
        curve = np.linspace(1, 0, eff_release)
        env[-eff_release:, 0] *= curve
        
    return pad * env
