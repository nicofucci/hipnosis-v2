@dataclass
class SessionStage:
    name: str # e.g. "Induction"
    duration_sec: float
    carrier_start_hz: float
    carrier_end_hz: float
    beat_start_hz: float
    beat_end_hz: float
    texture_type: str = "pink"
    volume_db: float = -3.0
