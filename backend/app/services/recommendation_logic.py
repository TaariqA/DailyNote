from sqlalchemy.orm import Session
from sqlalchemy import select, func
import json

from backend.app.core.config import settings
from backend.app.models.fragrance import Fragrance
from backend.app.services.user_frag_collection_logic import retrieve_user_fragrance_joins
from backend.app.models.userfragcollection import UserFragJoin
from backend.app.schemas.recommendation import Recommendation_Set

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
    return list(db.scalars(statement).all())


#needs a helper to generate affiliate code fragrance lookup links, will likely use amazon
#maybe a table/row in the db to hold each user's most recent rec
def gen_recommendation(user_id: int, season: str, db: Session):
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

    prompt = (
        f"User's Collection:\n{json.dumps(user_collection_data)}\n\n"
        f"Recommend 3 different fragrances for {season} based on the user's collection above.\n"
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

    return Recommendation_Set.model_validate_json(recommendation.output_text)