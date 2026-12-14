from backend.app.models.fragrance import Fragrance
from sqlalchemy.orm import Session

from fastapi import HTTPException

def get_fragrance_by_id(frag_id: int, db: Session):
    frag = db.get(Fragrance,frag_id)

    if frag is None:
        raise HTTPException(status_code=404, detail="Fragrance Not Found")

    return frag