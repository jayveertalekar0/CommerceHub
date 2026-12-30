from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: Decimal
    quantity: int
    status: str

    ConfigDict(from_attributes=True)

class OrderResponse(BaseModel):
    id: int
    total_amount: Decimal
    status: str
    created_at: datetime
    items: list[OrderItemResponse]

    ConfigDict(from_attributes=True)

class OrderItemStatusUpdate(BaseModel):
    new_status: Literal["PROCESSING","SHIPPED","DELIVERED"]

class PaginatedSellerOrderItemsResponse(BaseModel):
    total : int
    page : int
    limit : int
    total_pages : int
    items : list[OrderItemResponse]

class SellerOrderDetailsResponse(BaseModel):
    order_id :int
    order_status : str
    order_created_at : datetime
    seller_product_total : Decimal
    items : list[OrderItemResponse]
