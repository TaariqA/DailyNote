from pydantic import BaseModel
from typing import Literal

#Forces a user's choice of season to be either winter, sprint, fall, summer. Will have a select menu in the frontend
class season_choice(BaseModel):
    choice: Literal["winter", "spring", "autumn", "summer"]

class recommendation(BaseModel):
    frag_id: int
