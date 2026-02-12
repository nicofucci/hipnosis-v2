"""
Quality Scorer for hypnotherapy audio.
Evaluates and scores the hypnotic effectiveness of audio tracks.
"""

import numpy as np
from typing import Dict, Any, Optional
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)


class QualityScorer:
    """
    Scores hypnotherapy audio on multiple criteria.
    
    Scoring weights:
    - Voice clarity: 25%
    - Binaural effectiveness: 20%
    - Frequency balance: 15%
    - Stereo field: 15%
    - Pause structure: 15%
    - Enhancement layers: 10%
    """
    
    WEIGHTS = {
        "voice_clarity": 0.25,
        "binaural_effectiveness": 0.20,
        "frequency_balance": 0.15,
        "stereo_field": 0.15,
        "pause_structure": 0.15,
        "enhancement_layers": 0.10,
    }
    
    def __init__(self):
        pass
    
    def score(self, analysis_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate quality score from spectral analysis report.
        
        Args:
            analysis_report: Output from SpectralAnalyzer.analyze()
            
        Returns:
            Dict with individual scores and total
        """
        scores = {}
        
        # Voice clarity score
        scores["voice_clarity"] = self._score_voice(
            analysis_report.get("voice", {})
        )
        
        # Binaural effectiveness
        scores["binaural_effectiveness"] = self._score_binaural(
            analysis_report.get("binaural", {}),
            analysis_report.get("stereo", {})
        )
        
        # Frequency balance
        scores["frequency_balance"] = self._score_frequency_balance(
            analysis_report.get("frequency_bands", {})
        )
        
        # Stereo field
        scores["stereo_field"] = self._score_stereo(
            analysis_report.get("stereo", {})
        )
        
        # Pause structure
        scores["pause_structure"] = self._score_pauses(
            analysis_report.get("pauses", {}),
            analysis_report.get("duration_seconds", 0)
        )
        
        # Enhancement layers (Solfeggio)
        scores["enhancement_layers"] = self._score_enhancements(
            analysis_report.get("solfeggio", {})
        )
        
        # Calculate weighted total
        total = sum(
            scores[key] * weight
            for key, weight in self.WEIGHTS.items()
        )
        
        # Determine quality tier
        if total >= 90:
            tier = "ELITE"
        elif total >= 80:
            tier = "EXCELLENT"
        elif total >= 70:
            tier = "GOOD"
        elif total >= 55:
            tier = "ACCEPTABLE"
        else:
            tier = "NEEDS_IMPROVEMENT"
        
        return {
            "scores": scores,
            "total": round(total, 1),
            "tier": tier,
            "weights": self.WEIGHTS,
            "recommendations": self._get_recommendations(scores),
        }
    
    def _score_voice(self, voice_data: Dict) -> float:
        """Score voice clarity and characteristics."""
        if not voice_data.get("detected"):
            return 50  # Neutral if no voice
        
        score = 60  # Base score for having voice
        
        # F0 in optimal range for hypnosis (100-150 Hz = deep male)
        f0 = voice_data.get("f0_mean_hz", 150)
        if f0 < 130:
            score += 25  # Deep voice is ideal
        elif f0 < 180:
            score += 15
        else:
            score += 5
        
        # Voice percentage (40-70% is ideal)
        voice_pct = voice_data.get("voice_percentage", 50)
        if 40 <= voice_pct <= 70:
            score += 15
        elif 30 <= voice_pct <= 80:
            score += 10
        else:
            score += 5
        
        return min(100, score)
    
    def _score_binaural(
        self,
        binaural_data: Dict,
        stereo_data: Dict
    ) -> float:
        """Score binaural beat effectiveness."""
        if not binaural_data.get("detected"):
            return 30  # Low score if no binaural
        
        score = 50  # Base for having binaural
        
        # Beat frequency in optimal range
        beat_hz = binaural_data.get("average_beat_hz", 10)
        if beat_hz < 8:  # Delta/Theta
            score += 30  # Deep states are most effective
        elif beat_hz < 13:  # Alpha
            score += 25
        else:
            score += 15
        
        # Stereo separation needed for binaural
        correlation = stereo_data.get("correlation", 1.0)
        if correlation < 0.6:
            score += 20  # Good separation
        elif correlation < 0.8:
            score += 10
        
        return min(100, score)
    
    def _score_frequency_balance(self, bands: Dict) -> float:
        """Score frequency distribution."""
        if not bands:
            return 50
        
        score = 50
        
        # Ideal for hypnosis: bass-heavy but not overwhelming
        bass = bands.get("bass", 0) + bands.get("sub_bass", 0)
        mid = bands.get("mid", 0) + bands.get("low_mid", 0)
        high = bands.get("high", 0) + bands.get("high_mid", 0)
        
        # Ideal: 50-70% bass, 20-40% mid, 5-15% high
        if 50 <= bass <= 70:
            score += 20
        elif 40 <= bass <= 80:
            score += 10
        
        if 20 <= mid <= 40:
            score += 15
        elif 10 <= mid <= 50:
            score += 8
        
        if 5 <= high <= 15:
            score += 15
        elif high <= 25:
            score += 8
        
        return min(100, score)
    
    def _score_stereo(self, stereo_data: Dict) -> float:
        """Score stereo field properties."""
        if not stereo_data:
            return 40  # Mono is not ideal
        
        score = 50
        
        # Width score (ideal: 0.3-0.6)
        width = stereo_data.get("width_score", 0)
        if 0.3 <= width <= 0.6:
            score += 30
        elif 0.2 <= width <= 0.7:
            score += 20
        elif width > 0.1:
            score += 10
        
        # Balance (centered is best)
        balance = abs(stereo_data.get("balance", 0))
        if balance < 0.05:
            score += 20
        elif balance < 0.1:
            score += 15
        elif balance < 0.2:
            score += 10
        
        return min(100, score)
    
    def _score_pauses(self, pause_data: Dict, duration: float) -> float:
        """Score pause structure."""
        if not pause_data or pause_data.get("count", 0) == 0:
            return 40  # Pauses are important
        
        score = 50
        
        # Pauses per minute (ideal: 1-3 per minute)
        count = pause_data.get("count", 0)
        if duration > 0:
            pauses_per_min = count / (duration / 60)
            if 1 <= pauses_per_min <= 3:
                score += 25
            elif 0.5 <= pauses_per_min <= 5:
                score += 15
        
        # Mean duration (ideal: 1-3 seconds)
        mean_dur = pause_data.get("mean_duration_s", 0)
        if 1 <= mean_dur <= 3:
            score += 25
        elif 0.5 <= mean_dur <= 5:
            score += 15
        
        return min(100, score)
    
    def _score_enhancements(self, solfeggio_data: Dict) -> float:
        """Score enhancement layers (Solfeggio, etc.)."""
        if not solfeggio_data:
            return 30
        
        detected = solfeggio_data.get("detected_count", 0)
        
        if detected >= 3:
            return 100
        elif detected >= 2:
            return 85
        elif detected >= 1:
            return 70
        else:
            return 40
    
    def _get_recommendations(self, scores: Dict[str, float]) -> list:
        """Generate improvement recommendations."""
        recommendations = []
        
        if scores.get("voice_clarity", 100) < 70:
            recommendations.append("Consider using a deeper voice tone")
        
        if scores.get("binaural_effectiveness", 100) < 70:
            recommendations.append("Add or strengthen binaural beats")
        
        if scores.get("frequency_balance", 100) < 70:
            recommendations.append("Increase bass frequencies for relaxation")
        
        if scores.get("stereo_field", 100) < 70:
            recommendations.append("Widen stereo field for immersion")
        
        if scores.get("pause_structure", 100) < 70:
            recommendations.append("Add more strategic pauses between suggestions")
        
        if scores.get("enhancement_layers", 100) < 70:
            recommendations.append("Add Solfeggio frequencies (528, 396 Hz)")
        
        return recommendations


def score_audio(analysis_report: Dict[str, Any]) -> Dict[str, Any]:
    """Quick function to score audio quality."""
    scorer = QualityScorer()
    return scorer.score(analysis_report)
