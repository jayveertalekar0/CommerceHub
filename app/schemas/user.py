from pydantic import BaseModel, Field, EmailStr, ConfigDict

from app.schemas.store import StoreResponse


class UserCreate(BaseModel):
    username : str = Field(...,min_length=3)
    email : EmailStr = Field(...)

class UserResponse(BaseModel):
    id : int = Field(...)
    username : str = Field(...)
    email : EmailStr = Field(...)

    ConfigDict(from_attributes=True)