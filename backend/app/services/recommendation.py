from sqlalchemy.orm import Session
from sqlalchemy import select

import sys

print(sys.executable)
print(sys.version)

from google import genai

client = genai.Client()

def gen_user_recommendation(user_id: int):
    pass