from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class ClinicalFlag(str, Enum):
    ANXIETY = "anxiety"
    DEPRESSION = "depression"
    INSOMNIA = "insomnia"
    PTSD = "ptsd"
    PSYCHOSIS_HISTORY = "psychosis_history"
    SEIZURE_HISTORY = "seizure_history"
    NONE = "none"

class InductionStyle(str, Enum):
    DIRECT = "direct"
    PERMISSIVE = "permissive"
    CONFUSIONAL = "confusional"
    FIXATION = "fixation"

class BrainwaveBand(str, Enum):
    BETA = "Beta"
    ALPHA = "Alpha"
    THETA = "Theta"
    DELTA = "Delta"

class SafetyProfile(BaseModel):
    user_id: str
    clinical_flags: List[ClinicalFlag] = Field(default_factory=list)
    max_daily_sessions: int = 2
    requires_grounding: bool = True
    
class SessionConstraints(BaseModel):
    allowed: bool
    reason: Optional[str] = None
    max_depth: BrainwaveBand
    max_duration_sec: int
    prohibited_frequencies: List[str] = Field(default_factory=list)
    forced_induction_style: Optional[InductionStyle] = None

class TextValidationResult(BaseModel):
    is_safe: bool
    flagged_phrases: List[str]
    risk_score: float # 0.0 to 1.0
    sanitized_text: Optional[str] = None
