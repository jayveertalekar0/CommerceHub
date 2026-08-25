from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class CreateUserRequest(BaseModel):
    email : str
    password : str
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None

class UserResponse(BaseModel):
    id : UUID
    email : str
    first_name: str | None = None
    last_name : str | None = None
    phone : str | None = None
    role : str
    created_at : datetime
    updated_at : datetime

