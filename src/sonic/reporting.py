"""
REALITY ENGINE - RESEARCH REPORTING
Módulo de observación científica para validación de estados.
Genera "State Trajectory Logs" y calcula métricas objetivas.
"""

import json
import time
import numpy as np
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
from src.sonic.models import SoundGenome

@dataclass
class TrajectoryPoint:
    t: float
    hrv: Optional[float]
    depth: float
    genome: Dict[str, float]

@dataclass
class SessionReport:
    session_id: str
    timestamp: str
    duration_sec: float
    trajectory: List[TrajectoryPoint] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)

class ResearchLogger:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.start_time = time.time()
        self.trajectory: List[TrajectoryPoint] = []
        self.stress_events: List[float] = [] # Timestamps of stress onset
        
    def log_frame(self, t_rel: float, hrv: Optional[float], depth: float, genome: SoundGenome):
        """
        Registra un punto en la trayectoria del estado.
        """
        # Detect Stress Event (heuristic: HRV drop significant)
        if hrv and hrv < 30.0: # Threshold for 'Event'
             # Simple debounce/logic could go here
             if not self.stress_events or (t_rel - self.stress_events[-1] > 10.0):
                 self.stress_events.append(t_rel)

        point = TrajectoryPoint(
            t=round(t_rel, 2),
            hrv=round(hrv, 2) if hrv else None,
            depth=round(depth, 3),
            genome={
                "den": round(genome.density, 3),
                "bri": round(genome.brightness, 3),
                "mot": round(genome.motion, 3),
                "coh": round(genome.coherence, 3),
                "grav": round(genome.gravity, 3)
            }
        )
        self.trajectory.append(point)
        
    def calculate_metrics(self) -> Dict[str, float]:
        """
        Calcula métricas objetivas de la sesión.
        """
        if not self.trajectory:
            return {}
            
        # 1. State Stability Index (SSI)
        # Varianza del Depth Index (menor es mejor si el objetivo es sostener)
        depths = [p.depth for p in self.trajectory]
        ssi = np.var(depths)
        
        # 2. Adaptation Latency
        # Tiempo promedio desde estrés (HRV < 30) hasta respuesta del sistema (Brightness sube)
        # Simplified: Just reporting number of adaptations
        adaptation_count = len(self.stress_events)
        
        # 3. Depth Gain Ratio
        # Pendiente de profundización (Depth final - Depth inicial) / Minutos
        if len(depths) > 1:
            depth_gain = (depths[-1] - depths[0])
            duration_min = (self.trajectory[-1].t) / 60.0
            depth_gain_ratio = depth_gain / max(1.0, duration_min)
        else:
            depth_gain_ratio = 0.0
            
        return {
            "stability_index_ssi": round(float(ssi), 4),
            "adaptation_events": adaptation_count,
            "depth_gain_ratio": round(float(depth_gain_ratio), 4),
            "max_depth": round(float(max(depths)), 2)
        }
        
    def finalize(self) -> SessionReport:
        duration = time.time() - self.start_time
        metrics = self.calculate_metrics()
        
        return SessionReport(
            session_id=self.session_id,
            timestamp=time.ctime(self.start_time),
            duration_sec=round(duration, 2),
            trajectory=self.trajectory,
            metrics=metrics
        )
        
    def save_report(self, filename: str):
        report = self.finalize()
        with open(filename, 'w') as f:
            json.dump(asdict(report), f, indent=2)
        return filename
