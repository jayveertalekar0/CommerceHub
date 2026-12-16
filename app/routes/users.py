from typing import List
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import Select
from app.database import get_db
from app.models.enums import UserRoles
from app.models.user import User
from app.schemas.user import UserResponse, UserCreate
from app.security import verify_password, hash_password, create_access_token, decode_access_token, get_current_user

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

@router.post("/users/create",response_model=UserResponse)
def create_user(user_data : UserCreate, db: Session = Depends(get_db)):
    user = db.query(User).where(User.email == user_data.email).first()
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        email=user_data.email,
        username=user_data.username,
        password_hash=hash_password(user_data.password),
        role=UserRoles.CUSTOMER
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.put("/users/{user_id}",response_model=UserResponse)
def update_user_email(user_id:int,email : str ,db: Session = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    user = db.execute(Select(User).where(User.id == user_id)).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id != current_user.id:
        raise HTTPException(status_code=403, detail="unauthorized")

    user.email = email

    db.commit()
    db.refresh(user)

    return user

@router.delete("/users/{user_id}")
def delete_user(user_id:int,db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    statement = Select(User).where(User.id == user_id)
    user = db.execute(statement).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id != current_user.id:
        raise HTTPException(status_code=403, detail="unauthorized"
                                                    "")
    db.delete(user)
    db.commit()

    return {"status": "User deleted"}

@router.post("/user/login")
def user_login(form_data : OAuth2PasswordRequestForm = Depends(),
               db: Session = Depends(get_db)):
    statement = Select(User).where(User.email == form_data.username)
    user = db.execute(statement).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=401,detail="unauthorized")

    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401,detail="unauthorized")

    token = create_access_token({"sub":str(user.id)})

    return {"access_token": token,
            "token_type": "bearer",
            }

@router.get("/user/me",response_model=UserResponse)
def get_me(current_user : User = Depends(get_current_user)):
    return current_user
