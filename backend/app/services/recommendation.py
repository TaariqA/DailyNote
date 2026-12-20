from sqlalchemy.orm import Session
from sqlalchemy import select
from backend.app.core.config import settings

from google import genai

genai.configure(api_key=settings.gemini_key)
client = genai.Client()

interaction = client.interactions.create(
)

def gen_user_recommendation(user_id: int):
    pass