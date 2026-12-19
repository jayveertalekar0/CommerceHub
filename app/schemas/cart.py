from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class CartItemCreate(BaseModel):
    product_id: int = Field(...)
    quantity: int = Field(...,ge=1)

class CartItemResponse(BaseModel):
    id : int
    cart_id : int
    product_id : int
    quantity : int

    ConfigDict(from_attributes=True)

class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)

class CartProductResponse(BaseModel):
    product_id : int
    product_name : str
    price :Decimal
    quantity : int
    subtotal: Decimal

    ConfigDict(from_attributes=True)

class CartResponse(BaseModel):
    cart_id : int | None
    items : list[CartProductResponse]
    total_items : int
    total_price : Decimal

    ConfigDict(from_attributes=True)
