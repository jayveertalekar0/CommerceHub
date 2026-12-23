from typing import List, Literal
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import EmailStr
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.carts import Cart
from app.models.enums import UserRoles
from app.models.orders import Order
from app.models.store import Store
from app.models.user import User
from app.schemas.user import UserResponse, UserCreate
from app.security import verify_password, hash_password, create_access_token, decode_access_token, get_current_user, \
    required_role

router = APIRouter(tags=["users"])

@router.get("/users",response_model=List[UserResponse])
def get_users(page : int = Query(1,ge=1),
              limit : int = Query(10,ge=1,le=100),
              sort_by : Literal["id","username","email"] = "id",
              sort_order :Literal["asc","desc"] = "asc",
              db: Session = Depends(get_db),
              current_user: User = Depends(required_role([UserRoles.ADMIN]))):

    sort_columns = {
        "id":User.id,
        "username":User.username,
        "email":User.email
    }

    sort_column = sort_columns[sort_by]

    if sort_order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    statement = select(User).order_by(sort_column).offset((page - 1) * limit).limit(limit)

    users = db.scalars(statement).all()

    return users


@router.get("/users/{user_id}",response_model=UserResponse)
def get_user(user_id : int, db : Session = Depends(get_db),
             current_user : User = Depends(get_current_user)):
    user = db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if (user.id != current_user.id and current_user.role != UserRoles.ADMIN):
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    return user


@router.post("/users/create",response_model=UserResponse)
def create_user(user_data : UserCreate, db: Session = Depends(get_db)):
    try:
        existing_user = db.scalar(select(User).where(User.email == user_data.email))
        if existing_user:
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

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="unable to create user")


@router.put("/users/{user_id}",response_model=UserResponse)
def update_user_email(user_id:int,email : EmailStr ,
                      db: Session = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    try :
        user = db.scalar(select(User).where(User.id == user_id))
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.id != current_user.id:
            raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

        if user.email == email:
            return user

        existing_email = db.scalar(select(User.id).where(User.email == email,
                                        User.id != current_user.id))
        if existing_email:
            raise HTTPException(status_code=409, detail="Email already registered")

        user.email = email
        db.commit()
        db.refresh(user)
        return user

    except HTTPException:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="unable to update user")


@router.delete("/users/{user_id}")
def delete_user(user_id:int,db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    try:
        user = db.scalar(select(User).where(User.id == user_id).with_for_update())
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.id != current_user.id:
            raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

        has_store = db.scalar(select(Store.id).where(Store.owner_id == user_id))
        has_order = db.scalar(select(Order.id).where(Order.user_id == user.id).limit(1))
        has_cart = db.scalar(select(Cart.id).where(Cart.user_id == user.id).limit(1))

        if has_cart or has_store or has_order:
            raise HTTPException(status_code=409, detail="cannot delete user with existing stores,orders or cart")

        db.delete(user)
        db.commit()

        return {"status" : "user deleted"}
    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="unable to delete user")


@router.post("/user/login")
def user_login(form_data : OAuth2PasswordRequestForm = Depends(),
               db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form_data.username))
    if not user or not verify_password(form_data.password,user.password_hash):
        raise HTTPException(status_code=401,detail="Invalid username or password",
                            headers={"WWW-Authenticate": "Bearer"})

    token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token" : token,
        "token_type" : "bearer"

@router.get("/user/me",response_model=UserResponse)
def get_me(current_user : User = Depends(get_current_user)):
    return current_user
