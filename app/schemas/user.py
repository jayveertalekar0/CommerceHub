from pydantic import BaseModel, Field, EmailStr, ConfigDict

from app.models.enums import UserRoles

class UserCreate(BaseModel):
    username : str = Field(...,min_length=3)
    email : EmailStr = Field(...)
    password : str = Field(...)

class UserResponse(BaseModel):
    id : int
    username : str
    email : EmailStr
    role : UserRoles

    ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email : EmailStr = Field(...)
    password : str = Field(...)

