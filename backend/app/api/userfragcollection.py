from fastapi import APIRouter, Depends
from backend.app.schemas.userfragcollection import FragranceEntry, UserFragranceLink, UserFragranceLinkDelete
from backend.app.services.user_frag_collection_logic import remove_user_fragrance_join, join_user_to_frag, retrieve_user_fragrance_joins
from backend.app.core.security import get_current_user
from backend.app.schemas.fragrance import Fragrance

from sqlalchemy.orm import Session
from backend.app.db.session import get_db

router = APIRouter()

#[DONE]NEEDS PROTECTION (MAKE SURE YOU CAN ONLY JOIN TO YOUR OWN ID)
@router.post("/users/fragrances/{frag_id}", response_model=UserFragranceLink)
def add_fragrance_link(fragrance_entry: FragranceEntry, user = Depends(get_current_user), db: Session = Depends(get_db)):
    return join_user_to_frag(fragrance_entry, user.user_id, db)

#NEEDS PROTECTION (MAKE SURE YOU CAN ONLY REMOVE JOIN PAIRED WITH YOUR ID)
@router.delete("/users/{user_id}/fragrances/{frag_id}", response_model=UserFragranceLinkDelete)
def delete_fragrance_link(link_id: int, db: Session = Depends(get_db)):
    return remove_user_fragrance_join(link_id, db)

#[DONE]NEEDS PROTECTION (MAKE SURE YOU CAN ONLY RETRIEVE YOUR OWN FRAGRANCES)
@router.get("/users/me/fragrances", response_model=list[Fragrance])
def retrieve_user_fragrance_collection(user = Depends(get_current_user), db:Session = Depends(get_db)):
    return retrieve_user_fragrance_joins(user.user_id, db)