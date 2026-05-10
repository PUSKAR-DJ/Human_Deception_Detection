from pydantic import BaseModel
from typing import Optional

class VoiceAnalysisResult(BaseModel):
    timestamp: str  # ISO-8601
    pause_duration: float
    speech_rate: float
    pitch_variance: float
    loudness: float
    is_speaking: bool = False
