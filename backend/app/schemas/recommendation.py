from pydantic import BaseModel
from typing import Literal

#
class season_choice(BaseModel):
    VALID_OPTIONS: Literal["Winter", "Spring", "Fall", "Summer"]

