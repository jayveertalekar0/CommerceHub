
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.security import required_role
from app.models.enums import UserRoles
from app.models.user import User

from app.schemas.order import (
    OrderItemResponse,
    OrderItemStatusUpdate,
    PaginatedSellerOrderItemsResponse,
    SellerOrderDetailsResponse,
)

from app.services.seller_service import (
    get_seller_order_items_service,
    get_seller_order_details_service,
    update_seller_order_item_status_service,
)


router = APIRouter(tags=["seller"])


@router.get(
    "/orders/seller/items",
    response_model=PaginatedSellerOrderItemsResponse,
)
def get_order_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    sort_by: Literal["id", "price", "quantity"] = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    user: User = Depends(required_role([UserRoles.SELLER])),
    db: Session = Depends(get_db),
):
    return get_seller_order_items_service(
        page,
        limit,
        sort_by,
        sort_order,
        user,
        db,
    )


@router.get(
    "/orders/seller/items/{order_id}",
    response_model=SellerOrderDetailsResponse,
)
def get_order_by_order_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        required_role([UserRoles.SELLER])
    ),
):
    return get_seller_order_details_service(
        order_id,
        current_user,
        db,
    )


@router.patch(
    "/orders/seller/items/{item_id}/status",
    response_model=OrderItemResponse,
)
def update_order_status(
    item_id: int,
    data: OrderItemStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(required_role([UserRoles.SELLER])),
):
    return update_seller_order_item_status_service(
        item_id,
        data.new_status,
        user,
        db,
    )
