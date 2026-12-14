from typing import List

from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import Select
from app.database import get_db
from app.models.user import User
from app.models.store import Store
from app.schemas.store import StoreResponse, StoreCreate
from app.schemas.user import UserResponse, UserCreate

router = APIRouter(tags=["users"])

@router.get("/users",response_model=List[UserResponse])
def get_users(db: Session = Depends(get_db)):
    statement = Select(User)
    users = db.execute(statement).scalars().all()
    return users if len(users) > 0 else []

@router.get("/users/{id}",response_model=UserResponse)
def get_user(user_id : int, db : Session = Depends(get_db)):
    statement = Select(User).where(User.id == user_id)
    user = db.execute(statement).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/users/test",response_model=UserResponse)
def create_user(user : UserCreate, db: Session = Depends(get_db)):
    new_user = User(
        email=user.email,
        username=user.username,
        password_hash="password"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.put("/users/{user_id}",response_model=UserResponse)
def update_user_email(user_id:int,email : str ,db: Session = Depends(get_db)):
    user = db.execute(Select(User).where(User.id == user_id)).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.email = email

    db.commit()
    db.refresh(user)

    return user

@router.delete("/users/{user_id}")
def delete_user(user_id:int,db: Session = Depends(get_db)):
    statement = Select(User).where(User.id == user_id)
    user = db.execute(statement).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"status": "User deleted"}

@router.post("/stores",response_model=StoreResponse)
def create_store(store_data : StoreCreate, owner_id : int
                 ,db:Session = Depends(get_db)):
    statement = Select(User).where(User.id == owner_id)
    user = db.execute(statement).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    new_store = Store(
        name=store_data.name,
        description=store_data.description,
        owner_id=owner_id
    )
    db.add(new_store)
    db.commit()
    db.refresh(new_store)

    return new_store