from fastapi import APIRouter, Depends
from backend.app.schemas.fragrance import Fragrance
from backend.app.core.security import get_current_user
from backend.app.services.fragrance_logic import get_fragrance_by_id

from sqlalchemy.orm import Session
from backend.app.db.session import get_db

router = APIRouter()

@router.get("/")
def health_check():
    return {"Fragrance routes": "Healthy!"}

#NEEDS PROTECTION (EVENTUALLY ONLY WANT ADMINS(me) TO HAVE THIS CAPABILITY)
#NOT MVP WORTHY, DATABASE ALREADY HAS PLENTY OF FRAGRANCES
'''
@router.post("/fragrances", response_model=Fragrance)
def new_fragrance(new_frag: Fragrance, db: Session = Depends(get_db)):
    #return add_new_fragrance_to_database(new_frag, db)
    pass
'''

#[DONE]NEEDS PROTECTION (ANY USER CAN DO THIS, JUST NEEDS TO BE LOGGED IN)
#Will allow users to search whatever fragrance they want within the database
@router.get("/fragrances/{frag_id}", response_model=Fragrance)
def get_fragrance(frag_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    return get_fragrance_by_id(frag_id, db)