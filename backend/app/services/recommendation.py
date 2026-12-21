from sqlalchemy.orm import Session
from sqlalchemy import select, func
import json

from backend.app.core.config import settings
from backend.app.models.fragrance import Fragrance
from backend.app.services.user_frag_collection_logic import retrieve_user_fragrance_joins

from google import genai

client = genai.Client(api_key=settings.gemini_key)

def fifty_frag_candidates(season: str, db: Session):
    if season == "winter" or season == "autumn":
        fragrances: list[Fragrance] = list(db.scalars(select(Fragrance).where(Fragrance.season == "winter" or Fragrance.season == "autumn").order_by(func.random()).limit(50)))
    elif season == "summer" or season == "spring":
        fragrances: list[Fragrance] = list(db.scalars(select(Fragrance).where(Fragrance.season == "spring" or Fragrance.season == "summer").order_by(func.random()).limit(50)))
    return fragrances

def gen_user_recommendation(user_id: int, season: str, db: Session):
    candidates = fifty_frag_candidates(season, db)

    recommendation = client.interactions.create(
    model="gemini-3.8-flash",
    input = "Recommend 3 Fragrances the user may like based on the user's collection "
            "and give an explanation as to why for each fragrance. Make sure to recommend fragrances " \
            "tailored for the provided season. If Spring or Summer is provided, look for Spring and Summer " \
            "Fragrances. If Winter or Fall is provided, look for Winter and Fall. " \
            "Only pull recommendations from the list of provided, do not make up a fragrance or look for one online.",
    generation_config= {
        "thinking_level": "medium",
        "response_mime_type": "application/json"
    }
    )