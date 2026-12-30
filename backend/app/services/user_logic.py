from backend.app.models.user import User
from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from typing import Optional
from backend.app.schemas.user import UserIn, UserOut, NameUpdate
from backend.app.models.userfragcollection import UserFragJoin
from backend.app.models.recommendations import Recommendation
from fastapi import HTTPException
from backend.app.core.password import password_hash

def get_user_by_id(user_id:int, db: Session) -> User:
    user = db.get(User, user_id)

    if user is None:
            raise HTTPException(status_code=404, detail="User Not Found")
    
    return user

def get_user_by_email(email: str, db: Session) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email))
    

def add_new_user_to_db(user: UserIn, db: Session) -> User:
    #work on function to hash user password
    email_check = db.scalar(select(User).where(User.email == user.email))
    if email_check is not None:
         raise HTTPException(status_code=409, detail="Account Already Exists")

    new_user = User(
                    email = user.email,
                    name = user.name,
                    password_hash = password_hash(user.password)
                    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return db.get(User, new_user.id)

def change_username(name_update: NameUpdate, user_info: UserOut, db: Session):
    user = db.get(User, user_info.user_id)

    if user is None:
           raise HTTPException(status_code=404, detail="User not found")

    new_name = name_update.new_name.strip()
    if not new_name:
         raise HTTPException(status_code=422, detail="Name cannot be empty")
    
    user.name = new_name
    db.commit()
    db.refresh(user)

    return user

def delete_user_by_id(user_id: int, db: Session):
    user = db.get(User, user_id)
    rec = db.get(Recommendation, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.execute(
         delete(UserFragJoin).where(UserFragJoin.user_id == user_id)
    )
    
    db.delete(user)
    db.delete(rec)
    db.commit()

    return {"Message": "Account Deleted"}