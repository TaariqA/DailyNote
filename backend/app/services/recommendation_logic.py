from sqlalchemy.orm import Session
from sqlalchemy import select, func
import json
from urllib.parse import urlencode
from datetime import datetime, timezone, timedelta

from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.models.fragrance import Fragrance
from backend.app.services.user_frag_collection_logic import retrieve_user_fragrance_joins
from backend.app.models.userfragcollection import UserFragJoin
from backend.app.models.recommendations import Recommendation as Recommendation_Table
from backend.app.schemas.recommendation import Recommendation_Set, Recommendation

from google import genai

client = genai.Client(api_key=settings.gemini_key)

def fifty_frag_candidates(user_id:int, season: str, db: Session) -> list[Fragrance]:
    seasons = (
        ["winter", "autumn"] if season.lower() in {"winter", "autumn"}
        else ["spring", "summer"]
    )

    owned_ids = select(UserFragJoin.frag_id).where(
        UserFragJoin.user_id == user_id
    )

    statement = (
        select(Fragrance)
        .where(
            Fragrance.season.in_(seasons),
            Fragrance.id.not_in(owned_ids)
        )
        .order_by(func.random())
        .limit(50)
    )
    candidates = list(db.scalars(statement).all())
    if len(candidates) < 3:
         raise HTTPException(status_code=409, detail="Insufficient Fragrances. At least 3 are required.")
    return candidates

#this helper fill out the slug + name + search link because i do not trust gemini to do it itself
def fill_recommendation_data(recommendations: list[Recommendation], db: Session):
    for rec in recommendations:
            frag_data = db.get(Fragrance, rec.frag_id)
            if frag_data is None:
                     raise HTTPException(status_code=400, detail="Recommendation Generaion Failure")
            rec.frag_name = frag_data.name
            rec.frag_slug = frag_data.slug
            rec.affiliate_search_link = "https://www.amazon.com/s?k=" + urlencode({"k": rec.frag_slug})

def recommendation_ready_check(user_id: int, db:Session) -> bool:
    current_rec = db.get(Recommendation_Table, user_id)
    if current_rec is None:
        #No recommendation row exist for the user, this is likely their first recommendation
        return True
    if current_rec.expires_at <= datetime.now(timezone.utc):
        #The user has an existing recommendation, but it has been 24 hours since
        return True
    #User has a recommendation, and it has been less than 24 hours
    raise HTTPException(status_code=429, detail="A recommendation can only be requested once every 24 hours.")
    
            

def gen_recommendation(user_id: int, season: str, db: Session) -> Recommendation_Set:
    recommendation_ready_check(user_id=user_id, db=db)

    candidates = fifty_frag_candidates(user_id, season, db)

    user_collection = retrieve_user_fragrance_joins(user_id, db)

    user_collection_data = [
        {
            "id": fragrance.id,
            "name": fragrance.name,
            "brand": fragrance.brand,
            "description": fragrance.description,
            "season": fragrance.season,
            "top_notes": fragrance.top_notes,
            "middle_notes": fragrance.middle_notes,
            "base_notes": fragrance.base_notes,
        }
        for fragrance in user_collection
    ]

    candidate_data = [
        {
            "id": fragrance.id,
            "name": fragrance.name,
            "brand": fragrance.brand,
            "description": fragrance.description,
            "season": fragrance.season,
            "top_notes": fragrance.top_notes,
            "middle_notes": fragrance.middle_notes,
            "base_notes": fragrance.base_notes,
        }
        for fragrance in candidates
    ]

    #need to figure out how to have gemini ONLY write the id and explanation
    #and ensure that every ID returned is in candidates & each ID is unique
    prompt = (
        f"User's Collection:\n{json.dumps(user_collection_data)}\n\n"
        f"Recommend 3 different fragrances for {season} based on the user's collection above and give an explanation for each fragrance in 150 words or less.\n"
        "If the user has nothing in their collection, recommend 3 random fragrances within the candidate list below.\n"
        "Only recommend from the candidate list below; do not invent fragrances.\n\n"
        f"Candidates:\n{json.dumps(candidate_data)}"
    )

    recommendation = client.interactions.create(
        model = "gemini-3.8-flash",
        input = prompt,
        response_format = {
            "type": "text",
            "mime_type": "application/json",
            "schema": Recommendation_Set.model_json_schema()
        },
        generation_config = {"thinking_level": "medium"}
    )

    if recommendation.output_text is None:
        raise RuntimeError("Gemini returned no text for the recommendation.")

    recommendations = Recommendation_Set.model_validate_json(recommendation.output_text)

    fill_recommendation_data([recommendations.rec1, recommendations.rec2, recommendations.rec3], db)
    
    #need to add recommendation data to database as well
    return recommendations