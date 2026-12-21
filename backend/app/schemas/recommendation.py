from pydantic import BaseModel
from typing import Literal

class Recommendation(BaseModel):
    frag_id: int
    frag_name: str
    explanation: str


class Recommendations(BaseModel):
    rec1: Recommendation
    rec2: Recommendation
    rec3: Recommendation