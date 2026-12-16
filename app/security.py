from datetime import datetime, timezone, timedelta
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt
import os
from dotenv import load_dotenv
from pwdlib import PasswordHash
from app.database import get_db
from app.models.enums import UserRoles
from app.models.user import User

load_dotenv()
hash = PasswordHash.recommended()
EXP_TIME = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES"))
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/user/login")

def hash_password(password : str ) -> str:
    return hash.hash(password)

def verify_password(password : str, hashed_password : str) -> bool:
    return hash.verify(password, hashed_password)

def create_access_token(data : dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=EXP_TIME)
    to_encode["exp"] = expire

    token = jwt.encode(payload=to_encode, algorithm=ALGORITHM, key=SECRET_KEY)
    return token

def decode_access_token(token : str)-> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token",
                            headers={"WWW-Authenticate": "Bearer"})

def get_current_user(token: str = Depends(oauth2_scheme),
                     db : Session = Depends(get_db)):
    user_id = decode_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.get(User, int(user_id))

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user

def required_role(allowed_roles : list[UserRoles]):
    def role_checker(user : User = Depends(get_current_user)):
        if user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return role_checker



