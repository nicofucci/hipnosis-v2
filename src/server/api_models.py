"""
REALITY SERVER - API MODELS
Definición de esquemas JSON para Request/Response.

IDIOMA: ESPAÑOL.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Any

class UserRequest(BaseModel):
    id: str
    name: str
    clinical_flags: List[str] = []
    recents: List[Any] = []

class SessionRequest(BaseModel):
    user: UserRequest
    goal: str
    duration_sec: int = 1200
    seed: Optional[int] = None
    render_max_sec: Optional[int] = None # Para truncar en pruebas

class ArtifactInfo(BaseModel):
    wav_path: str
    duration_sec: float
    sha256: str

class AuditInfo(BaseModel):
    policy_decisions: List[str]
    safety_modulations: List[str]

class SessionResponse(BaseModel):
    session_id: str
    plan_hash: str
    artifact: ArtifactInfo
    audit: AuditInfo
