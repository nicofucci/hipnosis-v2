"""
REALITY ENGINE ANALYZER - MODULE 5: VISUAL REPORT
Genera gráficos y el veredicto final.
"""

import matplotlib.pyplot as plt
import numpy as np
import librosa
import librosa.display
import os

def generate_visual_report(y: np.ndarray, sr: int, results: dict, output_dir: str):
    """
    Generates PNG plots and a summary MD.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. 3D Waterfall / Spectrogram
    plt.figure(figsize=(12, 6))
    D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
    librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='log')
    plt.colorbar(format='%+2.0f dB')
    plt.title('Espectrograma Neuroacústico')
    plt.savefig(f"{output_dir}/spectrogram.png")
    plt.close()
    
    # 2. Hardware Comparison (Phase)
    # Plot Impulse Response difference? Or just waveform zoom.
    # We will simulate and plot a transient zoom.
    from src.analysis.hardware import simulate_transducer
    
    # Create a test impulse or use a transient segment
    impulse = np.zeros(1000)
    impulse[100] = 1.0 # One click
    
    resp_std = simulate_transducer(impulse, sr, mode="standard")
    resp_plan = simulate_transducer(impulse, sr, mode="planar")
    
    plt.figure(figsize=(10, 4))
    plt.plot(resp_plan, label="Planar Magnetic (HiFi)", alpha=0.8)
    plt.plot(resp_std, label="Standard Dynamic (Smeared)", alpha=0.8, linestyle='--')
    plt.title("Simulación de Respuesta Transitoria: Glándula Pineal")
    plt.legend()
    plt.xlim(80, 200)
    plt.savefig(f"{output_dir}/hardware_comparison.png")
    plt.close()
    
    # 3. Verdict Text
    verdict = determine_verdict(results)
    
    report_md = f"""
# Reality Engine Analysis Report

**Verdict**: {verdict}

## 1. Integridad Espectral
- Solfeggio 528Hz: {results['spectral'].solfeggio_found.get(528.0, False)}
- Solfeggio 888Hz: {results['spectral'].solfeggio_found.get(888.0, False)}
- Solfeggio 963Hz: {results['spectral'].solfeggio_found.get(963.0, False)}
- Brainwave State: **{results['spectral'].brainwave_state}** ({results['spectral'].beat_frequency_mean:.2f} Hz)

## 2. Geometría Temporal
- Duración: {results['temporal'].duration_sec:.2f}s
- Climax Time: {results['temporal'].climax_time_sec:.2f}s
- **Phi Climax Ratio**: {results['temporal'].climax_ratio:.3f} (Ideal: 0.618)
- Phi Compliant: {'✅ YES' if results['temporal'].phi_compliant else '❌ NO'}

## 3. Bioacústica Vocal
- Voz Hipnótica (F0): {results['voice'].is_hypnotic_f0} ({results['voice'].mean_f0_hz:.1f}Hz)
- LPF 5kHz Safe: {results['voice'].spectral_tilt_ok}

## Visuals
![Spectrogram](spectrogram.png)
![Hardware](hardware_comparison.png)
    """
    
    with open(f"{output_dir}/report.md", "w") as f:
        f.write(report_md)
        
    return verdict

def determine_verdict(results) -> str:
    """
    Logic:
    - Optimal: Solfeggio OK + Phi OK + Voice OK
    - Incomplete: One missing
    - Ineffective: Critical missing (No binaural, bad voice)
    """
    score = 0
    total = 0
    
    # Check 1: Solfeggio (at least one)
    if any(results['spectral'].solfeggio_found.values()):
        score += 1
    total += 1
        
    # Check 2: Phi
    if results['temporal'].phi_compliant:
        score += 1
    total += 1
        
    # Check 3: Voice
    if results['voice'].is_hypnotic_f0:
        score += 1
    total += 1
    
    if score == total:
        return "OPTIMAL 🌟"
    elif score > 0:
        return "INCOMPLETE ⚠️"
    else:
        return "INEFFECTIVE ❌"
