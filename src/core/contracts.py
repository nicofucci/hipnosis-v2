"""
REALITY ENGINE - CORE CONTRACTS (v1.1.4)
Strict Pydantic data models for the internal API.
Includes deterministic hashing, canonical JSON serialization, and audit trails.
"""

import json
import hashlib
import re
from datetime import datetime, timezone
from typing import Literal, Optional, List, Dict, Any, Union
from uuid import uuid4

from pydantic import (
    BaseModel, 
    Field, 
    field_validator, 
    model_validator, 
    computed_field
)

# --- HELPER FUNCTIONS ---

def normalize_whitespace(text: str) -> str:
    """Collapses multiple spaces/newlines into single space and strips."""
    return re.sub(r'\s+', ' ', text).strip()

def sha256_hex(s: str) -> str:
    """Returns SHA256 hex digest of utf-8 string."""
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def _recursive_float_formatting(obj: Any) -> Any:
    """
    Recursively converts floats to string with fixed 6 decimal precision.
    Ensures deterministic serialization for hashing.
    """
    if isinstance(obj, float):
        return "{:.6f}".format(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: _recursive_float_formatting(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_recursive_float_formatting(x) for x in obj]
    elif isinstance(obj, tuple):
        return tuple(_recursive_float_formatting(x) for x in obj)
    return obj

def canonical_json(obj: Any) -> str:
    """
    Produces a canonical JSON string for hashing.
    Rules: sort_keys=True, separators=(',', ':'), no ascii ensure, UTF-8.
    Floats are normalized to 6 decimals fixed precision strings.
    """
    clean_obj = _recursive_float_formatting(obj)
    return json.dumps(
        clean_obj,
        sort_keys=True,
        separators=(',', ':'),
        ensure_ascii=False
    )

# --- CORE MODELS ---

class UserProfile(BaseModel):
    id: str
    name: str
    clinical_flags: List[str] = Field(default_factory=list)
    recents: List[str] = Field(default_factory=list)
    history_embedding_ref: Optional[str] = None
    # Basic audit
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SafetyProfile(BaseModel):
    """Projection of UserProfile for the Safety Engine."""
    user_id: str
    clinical_flags: List[str]
    recent_sessions_count: int = 0

class BrainwaveTarget(BaseModel):
    hz: float
    band: Literal['Delta', 'Theta', 'Alpha', 'Beta', 'Gamma']

class Phase(BaseModel):
    name: Literal['induction', 'deepener', 'therapy', 'awakening', 'sleep_handoff']
    duration_sec: int
    intensity: int

class PolicyDecision(BaseModel):
    rule_id: str
    reason: str
    field_modified: str
    value_before: Any
    value_after: Any
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ScriptContext(BaseModel):
    """Contexto efímero para la generación de guiones."""
    user_name: str = Field(default="User", min_length=1)  # v2.8 Nico Trigger + v3.4 Persistence
    current_mood: Literal['normal', 'anxious', 'tired', 'excited'] = 'normal'
    preferred_place: str
    # Deep Transformation Fields
    pain_point: Optional[str] = None
    miracle_desire: Optional[str] = None
    gratitude_anchors: Optional[List[str]] = None

class SessionPlan(BaseModel):
    """
    The Master Blueprint for a Session.
    State: HARDENED v1.1.4
    """
    # ID
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    
    # Audit
    template_id: str
    template_version: str
    selection_reason: str
    policy_set_version: str
    
    # Structure
    phases: List[Phase]
    
    # Physics
    brainwave_target: BrainwaveTarget
    entrainment_mode: Literal['binaural', 'isochronic', 'none']
    
    # Detailed Audit
    policy_decisions: List[PolicyDecision] = Field(default_factory=list)
    safety_modulations_applied: List[str] = Field(default_factory=list)
    
    # Meta
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Integrity
    plan_hash: Optional[str] = None

    @computed_field
    def headphones_required(self) -> bool:
        """Derived property. True only if binaural mode is active."""
        return self.entrainment_mode == 'binaural'

    def compute_plan_hash(self) -> str:
        """Computes SHA256 of the Canonical JSON of this plan (excluding volatile fields)."""
        data = self.model_dump(exclude={'generated_at', 'plan_hash'})
        
        # Remove volatile timestamps from policy_decisions to ensure deterministic hash
        if 'policy_decisions' in data and data['policy_decisions']:
            for decision in data['policy_decisions']:
                decision.pop('timestamp', None)
        
        # Serialize canonically
        json_str = canonical_json(data)
        
        # Hash
        return sha256_hex(json_str)

    @model_validator(mode='after')
    def set_plan_hash(self) -> 'SessionPlan':
        """Auto-sets the plan_hash if not provided."""
        if self.plan_hash is None:
            self.plan_hash = self.compute_plan_hash()
        return self

class ScriptSegment(BaseModel):
    text: str
    tags: Dict[str, Any] = Field(default_factory=dict)
    timing_est_ms: int

class ScriptDraft(BaseModel):
    session_id: str
    segments: List[ScriptSegment]
    policy_set_version: str
    safety_hash: Optional[str] = None
    
    @model_validator(mode='after')
    def compute_safety_hash(self) -> 'ScriptDraft':
        """
        Hash = SHA256(CanonicalText + PolicySetVersion).
        CanonicalText = Join segments with newline + normalize whitespace.
        """
        if self.safety_hash is None:
            raw_text = "\n".join([s.text for s in self.segments])
            canon_text = normalize_whitespace(raw_text)
            payload = f"{canon_text}|{self.policy_set_version}"
            self.safety_hash = sha256_hex(payload)
        return self

# --- AUDIO CONTRACTS ---

class BinauralSpec(BaseModel):
    carrier_hz: float
    target_beat_hz: float
    waveform: Literal['sine', 'triangle', 'square']

class SoundPlan(BaseModel):
    binaural_layer: Optional[BinauralSpec] = None
    ambience_layer: Optional[Dict[str, Any]] = None 
    music_layer: Optional[Dict[str, Any]] = None
    
    def validate_against_plan(self, plan: SessionPlan):
        """
        Validates SoundPlan consistency against the SessionPlan physics.
        Does not mutate. Raises ValueError on mismatch.
        """
        if plan.entrainment_mode == 'none' and self.binaural_layer is not None:
            raise ValueError("Invariant Failed: SoundPlan has binaural_layer but SessionPlan.entrainment_mode is 'none'.")
        
        if plan.entrainment_mode != 'none' and self.binaural_layer is None:
             raise ValueError(f"Invariant Failed: SessionPlan requires {plan.entrainment_mode} but binaural_layer is None.")

class TrackSpec(BaseModel):
    type: Literal['voice', 'binaural', 'ambience', 'music']
    source_type: Literal['file', 'generator']
    source_ref: str
    start_ms: int
    gain_db: float
    pan: float
    loop: bool
    duck_group: int

    @field_validator('source_ref')
    @classmethod
    def validate_source_ref(cls, v: str) -> str:
        if not (v.startswith('gen:') or v.startswith('file:')):
             raise ValueError("source_ref must start with 'gen:' or 'file:'")
        
        if v.startswith('file:'):
            path_part = v[5:]
            if ':\\' in path_part or ':' in path_part:
                 raise ValueError("Absolute paths (drive letters) are forbidden in TrackSpec source_ref.")
            if path_part.startswith('/'):
                 raise ValueError("Absolute paths (root) are forbidden. Use relative paths.")
        return v

class MasteringSpec(BaseModel):
    target_lufs: float = -16.0
    true_peak_db: float = -1.0
    fade_in_sec: float = 2.0
    fade_out_sec: float = 5.0

class MixPlan(BaseModel):
    tracks: List[TrackSpec]
    mastering: MasteringSpec = Field(default_factory=MasteringSpec)

class SessionArtifact(BaseModel):
    uuid: str = Field(default_factory=lambda: str(uuid4()))
    container_path: str
    artifact_uri: str
    format: Literal['.reality']
    hash_sha256: str
    metadata: Dict[str, Any]

    @field_validator('artifact_uri')
    @classmethod
    def validate_uri(cls, v: str) -> str:
        if not v.startswith('reality://'):
            raise ValueError("artifact_uri must start with reality://")
        return v
