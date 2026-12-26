from pydantic import BaseModel

class Recommendation(BaseModel):
    frag_id: int
    frag_name: str
    frag_slug: str
    explanation: str
    affiliate_search_link: str
    
class Recommendation_Set(BaseModel):
    rec1: Recommendation
    rec2: Recommendation
    rec3: Recommendation