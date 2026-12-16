from typing import List

from pydantic import BaseModel, Field, EmailStr, ConfigDict

class StoreCreate(BaseModel):
    name : str = Field(default=None,min_length=2,max_length=150)
    description: str | None = Field(default=None,max_length=1000)

class StoreUpdate(BaseModel):
    name : str | None = Field(default=None,min_length=2,max_length=150)
    description: str | None = Field(default=None,max_length=1000)

class StoreResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    owner_id: int

    model_config = ConfigDict(
        from_attributes=True
    )

