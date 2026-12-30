from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

class ProductCreate(BaseModel):
    name : str = Field(...,min_length=2,max_length=150)
    description : str | None = Field(default=None,max_length=1000)
    price : Decimal = Field(...,max_digits=10,decimal_places=2,gt=0)
    stock : int = Field(default=0,ge=0)

class ProductResponse(BaseModel):
    id : int
    name : str
    description : str | None = None
    price : Decimal
    store_id : int
    stock : int

    ConfigDict(from_attributes=True)

class ProductUpdate(BaseModel):
    name : str | None = Field(default=None,min_length=2,max_length=150)
    description : str | None = Field(default=None,max_length=1000)
    price : Decimal | None = Field(default=None,gt=0,max_digits=10,decimal_places=2)
    stock : int | None = Field(default=None,ge=0)

class PaginatedProductResponse(BaseModel):
    total : int
    page : int
    limit : int
    total_pages : int
    products : list[ProductResponse]
