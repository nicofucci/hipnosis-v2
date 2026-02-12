import math
from abc import ABC, abstractmethod
from typing import List, Tuple, Type
from src.core.contracts import Phase, BrainwaveTarget, SafetyProfile

class HypnosisTemplate(ABC):
    """Abstract Base Class for all Hypnosis Session Templates."""
    
    def __init__(self):
        self.id = self.__class__.__name__
        self.version = "1.0"
        self.description = "Base Template"
        self.tags = [] # e.g. 'anxiety', 'sleep', 'general'
        self.min_duration_sec = 600

    @abstractmethod
    def generate_structure(self, total_duration_sec: int) -> List[Phase]:
        """Calculates phase timing based on total duration curve."""
        pass

    @abstractmethod
    def get_physics(self) -> Tuple[BrainwaveTarget, str]:
        """Returns (BrainwaveTarget, entrainment_mode)."""
        pass
    
    def validate_safety(self, profile: SafetyProfile) -> bool:
        """Returns True if this template is safe for the given profile."""
        # Simple safety check - placeholder for v1.1.4
        # In the future, check clinical_flags against template tags.
        return True

# --- CONCRETE TEMPLATES ---

class ProgressiveRelaxationTemplate(HypnosisTemplate):
    def __init__(self):
        super().__init__()
        self.id = "t_progressive_relax_v1"
        self.description = "Standard Elman-style relaxation."
        self.tags = ["general", "stress", "beginner"]
        
    def generate_structure(self, total_duration_sec: int) -> List[Phase]:
        # Curve: 15% Induct, 25% Deep, 50% Therapy, 10% Awake
        t_induct = int(total_duration_sec * 0.15)
        t_deep = int(total_duration_sec * 0.25)
        t_awake = int(total_duration_sec * 0.10)
        t_therapy = total_duration_sec - (t_induct + t_deep + t_awake)
        
        return [
            Phase(name="induction", duration_sec=t_induct, intensity=3),
            Phase(name="deepener", duration_sec=t_deep, intensity=5),
            Phase(name="therapy", duration_sec=t_therapy, intensity=7),
            Phase(name="awakening", duration_sec=t_awake, intensity=2)
        ]

    def get_physics(self) -> Tuple[BrainwaveTarget, str]:
        # Standard Theta
        return (BrainwaveTarget(hz=6.0, band="Theta"), "binaural")

class RapidPeaceTemplate(HypnosisTemplate):
    def __init__(self):
        super().__init__()
        self.id = "t_rapid_peace_v1"
        self.description = "Short anxiety relief session (Alpha)."
        self.tags = ["anxiety", "panic", "fast"]
        self.min_duration_sec = 300
        
    def generate_structure(self, total_duration_sec: int) -> List[Phase]:
        # Curve: 30% Induct, 50% Therapy, 20% Grounding
        t_induct = int(total_duration_sec * 0.30)
        t_awake = int(total_duration_sec * 0.20)
        t_therapy = total_duration_sec - (t_induct + t_awake)
        
        return [
            Phase(name="induction", duration_sec=t_induct, intensity=4),
            Phase(name="therapy", duration_sec=t_therapy, intensity=5),
            Phase(name="awakening", duration_sec=t_awake, intensity=3)
        ]

    def get_physics(self) -> Tuple[BrainwaveTarget, str]:
        # Alpha (Calm Alertness) - Safer for high anxiety
        return (BrainwaveTarget(hz=10.0, band="Alpha"), "isochronic")

class DeepSleepTemplate(HypnosisTemplate):
    def __init__(self):
        super().__init__()
        self.id = "t_deep_sleep_v1"
        self.description = "Transition into deep Delta sleep."
        self.tags = ["insomnia", "sleep"]
        self.min_duration_sec = 1800  # 30 min - Elite Performance Standard
        
    def validate_safety(self, profile: SafetyProfile) -> bool:
        # Override to check specific sleep flags if needed
        return super().validate_safety(profile)
        
    def generate_structure(self, total_duration_sec: int) -> List[Phase]:
        # Curve: 20% Induct, 40% Deepener, 40% Sleep Handoff (No Awakening)
        t_induct = int(total_duration_sec * 0.20)
        t_deep = int(total_duration_sec * 0.40)
        t_handoff = total_duration_sec - (t_induct + t_deep)
        
        return [
            Phase(name="induction", duration_sec=t_induct, intensity=2),
            Phase(name="deepener", duration_sec=t_deep, intensity=4),
            Phase(name="sleep_handoff", duration_sec=t_handoff, intensity=1)
        ]

    def get_physics(self) -> Tuple[BrainwaveTarget, str]:
        # Delta
        return (BrainwaveTarget(hz=2.0, band="Delta"), "binaural")


# --- FACTORY ---

class TemplateLibrary:
    def __init__(self):
        self._templates: List[HypnosisTemplate] = [
            ProgressiveRelaxationTemplate(),
            RapidPeaceTemplate(),
            DeepSleepTemplate()
        ]

    def get_template(self, template_id: str) -> HypnosisTemplate:
        for t in self._templates:
            if t.id == template_id:
                return t
        raise ValueError(f"Template not found: {template_id}")

    def select_best_template(self, 
                           profile: SafetyProfile, 
                           target_goal: str = "general") -> HypnosisTemplate:
        """
        Heuristic selection logic.
        1. Filter by safety (tags).
        2. Match goal.
        3. Match clinical recommendation.
        """
        candidates = []
        
        # 0. Goal Mapping
        goal_map = {
            "sleep": "t_deep_sleep_v1",
            "anxiety": "t_rapid_peace_v1",
            "stress": "t_progressive_relax_v1",
            "general": "t_progressive_relax_v1"
        }
        
        preferred_id = goal_map.get(target_goal, "t_progressive_relax_v1")
        
        # 1. Check Preferred
        try:
            t = self.get_template(preferred_id)
            if t.validate_safety(profile):
                candidates.append(t)
        except ValueError:
            pass
            
        # 2. Fallback: Return standard if safe
        if not candidates:
            # Fallback logic could be more complex
            pass

        # Return best candidate
        if candidates:
            return candidates[0]
            
        # Absolute Fallback
        return self._templates[0]
