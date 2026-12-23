from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from app.models.orders import OrderItem, Order
from app.models.product import Product
from app.models.user import User
from app.database import get_db
from app.schemas.order import OrderItemResponse, OrderItemStatusUpdate
from app.security import required_role
from app.models.enums import UserRoles
from app.models.store import Store

router = APIRouter(tags=["seller"])

allowed_transitions = {
    "PENDING" : ["PROCESSING"],
    "PROCESSING" : ["SHIPPED"],
    "SHIPPED" : ["DELIVERED"],
    "DELIVERED" : [],
    "CANCELLED" : []
}

@router.get("/orders/seller/items")
def get_order_products(page : int = Query(1,ge=1),
                       limit : int = Query(10,ge=1,le=100),
                       sort_by : Literal["id","price","quantity"] = "id",
                       sort_order : Literal["asc","desc"] = "asc",
                       user:User = Depends(required_role([UserRoles.SELLER])),
                       db:Session = Depends(get_db)):
    if sort_by == "id":
        sort_column = OrderItem.id
    elif sort_by == "price":
        sort_column = OrderItem.price
    elif sort_by == "quantity":
        sort_column = OrderItem.quantity

    if sort_order == "asc":
        sort_column = sort_column.asc()
    else:
        sort_column = sort_column.desc()

    statement = select(OrderItem).join(Product,OrderItem.product_id==Product.id).join(
        Store,Product.store_id==Store.id).where(Store.owner_id == user.id).order_by(
        sort_column,
        OrderItem.id.asc()).offset((page - 1) * limit).limit(limit)

    order_items = db.scalars(statement).all()
    return order_items


@router.get("/orders/seller/items/{order_id}")
def get_order_by_order_id(order_id:int,db:Session = Depends(get_db),
                          current_user:User = Depends(required_role([UserRoles.SELLER]))):
    order = db.scalar(select(Order).where(Order.id == order_id))
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    statement = select(OrderItem).join(Product,OrderItem.product_id==Product.id).join(
        Store,Product.store_id==Store.id).where(OrderItem.order_id == order_id,
                Store.owner_id == current_user.id).options(joinedload(OrderItem.product))
    items = db.scalars(statement).all()

    if not items:
        raise HTTPException(status_code=404, detail="Order not found for this seller")

    product_total = sum(item.price * item.quantity for item in items)

    return {
        "order ID" : order.id,
        "order status" : order.status,
        "order creation at" : order.created_at,
        "order total" : product_total,
        "Items": items
    }


@router.patch("/orders/seller/items/{item_id}/status",
              response_model=OrderItemResponse)
def update_order_status(item_id:int,
                        data : OrderItemStatusUpdate,
                        db:Session = Depends(get_db),
                        user:User = Depends(required_role([UserRoles.SELLER]))):
    try:
        item = db.scalar(select(OrderItem).where(OrderItem.id == item_id).with_for_update())
        if item is None:
            raise HTTPException(status_code=404, detail="Item not found")

        product = db.scalar(select(Product).join(Store, Product.store_id==Store.id).
                            where(Product.id == item.product_id))
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        if product.store.owner_id != user.id:
            raise HTTPException(status_code=403, detail="Permission denied")

        if data.new_status not in allowed_transitions[item.status]:
            raise HTTPException(status_code=400,detail="Invalid status transition")

        item.status = data.new_status

        db.commit()
        db.refresh(item)
        return item
    except HTTPException:
        db.rollback()
        raise
