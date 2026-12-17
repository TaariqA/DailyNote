from pydantic import BaseModel
from typing import Literal

#Forces a user's choice of season to be either winter, sprint, fall, summer. Will have a select menu in the frontend
class season_choice(BaseModel):
    VALID_OPTIONS: Literal["Winter", "Spring", "Fall", "Summer"]

