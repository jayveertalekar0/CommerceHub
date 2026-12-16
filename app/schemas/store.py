from typing import List

from pydantic import BaseModel, Field, EmailStr, ConfigDict

class StoreCreate(BaseModel):
    name : str
    description: str | None = None

class StoreResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    owner_id: int

    model_config = ConfigDict(
        from_attributes=True
    )

class StoreUpdate(BaseModel):
    name : str | None = None
    description: str | None = None