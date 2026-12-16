from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

class ProductCreate(BaseModel):
    name : str = Field(...,min_length=2,max_length=100)
    description : str | None = None
    price : Decimal = Field(..., gt=0)

class ProductResponse(BaseModel):
    id : int
    name : str
    description : str | None = None
    price : Decimal
    store_id : int

    ConfigDict(from_attributes=True)

class ProductUpdate(BaseModel):
    name : str | None = Field(default=None,min_length=2,max_length=100)
    description : str | None = None
    price : Decimal | None = Field(default=None,gt=0,max_digits=10,decimal_places=2)
