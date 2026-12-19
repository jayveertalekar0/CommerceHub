from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.orders import OrderItem, Order
from app.models.product import Product
from app.models.user import User
from app.database import get_db
from app.schemas.order import OrderItemResponse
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
def get_order_products(user:User = Depends(required_role([UserRoles.SELLER])),
                       db:Session = Depends(get_db)):
    stores = db.scalars(select(Store.id).where(Store.owner_id == user.id)).all()
    products = db.scalars(select(Product.id).where(Product.store_id.in_(stores))).all()
    order_items = db.scalars(select(OrderItem).where(OrderItem.product_id.in_(products))).all()
    return order_items

@router.get("/orders/seller/items/{order_id}")
def get_order_by_order_id(order_id:int,db:Session = Depends(get_db),
                          current_user:User = Depends(required_role([UserRoles.SELLER]))):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    store_ids = db.scalars(select(Store.id).
                        where(Store.owner_id == current_user.id)).all()
    product_ids = db.scalars(select(Product.id).
                             where(Product.store_id.in_(store_ids))).all()
    items = db.scalars(select(OrderItem).where(OrderItem.order_id == order.id,
                                OrderItem.product_id.in_(product_ids))).all()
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
def update_order_status(item_id:int,db:Session = Depends(get_db),
                        new_status : str = None,
                        user:User = Depends(required_role([UserRoles.SELLER]))):
    item = db.get(OrderItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    product = db.get(Product, item.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.store.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Permission denied")

    if new_status not in allowed_transitions[item.status]:
        raise HTTPException(status_code=400,detail="Invalid status transition")

    item.status = new_status

    db.commit()
    db.refresh(item)
    return item
