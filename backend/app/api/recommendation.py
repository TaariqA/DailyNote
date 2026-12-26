from fastapi import APIRouter, Depends
from typing import Literal

from sqlalchemy.orm import Session
from backend.app.core.security import get_current_user
from backend.app.db.session import get_db

from backend.app.services.recommendation_logic import gen_recommendation
from backend.app.schemas.recommendation import Recommendation_Set

router = APIRouter()

@router.get("/")
def health_check():
    return {"Recommendation Routes": "Healthy!"}

#needs a response model
#called as /recommendations/?season=winter [or whatever season]
@router.get("/recommendations/", response_model=Recommendation_Set)
def generate_fragrance_recommendation(season: Literal["winter", "spring", "autumn", "summer"],user = Depends(get_current_user), db: Session = Depends(get_db)):
    return gen_recommendation(user.user_id, season = season, db = db)
