from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session
from backend.app.core.security import get_current_user
from backend.app.db.session import get_db

from backend.app.schemas.user import UserOut
from backend.app.schemas.recommendation import season_choice
from backend.app.services.recommendation import gen_user_recommendation

router = APIRouter()

@router.get("/")
def health_check():
    return {"Recommendation Routes": "Healthy!"}

#needs a response model
@router.get("/recommendations/")
def generate_user_recommendation(season: season_choice,user = Depends(get_current_user), db: Session = Depends(get_db)):
    return gen_user_recommendation(user.user_id, season = season.choice, db = db)
