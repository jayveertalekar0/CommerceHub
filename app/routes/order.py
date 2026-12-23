from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException

from app.models.orders import Order, OrderItem
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderResponse
from app.security import get_current_user
from app.database import get_db
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.models.carts import Cart, CartItem

router = APIRouter(tags=["order"])


@router.post("/orders/checkout",response_model=OrderResponse)
def checkout(user : User = Depends(get_current_user),
             db : Session = Depends(get_db)):
    try:
        cart = db.scalar(select(Cart).where(Cart.user_id == user.id).with_for_update())
        if not cart:
            raise HTTPException(status_code=400, detail="cart not found")

        cart_items = db.scalars(select(CartItem).where(CartItem.cart_id == cart.id)).all()
        if not cart_items:
            raise HTTPException(status_code=400, detail="items not found")
        total_amount = Decimal("0.00")

        order = Order(
            user_id=user.id,
            total_amount=total_amount,
            status="PENDING"
        )
        db.add(order)
        db.flush()
        for cart_item in cart_items:
            if cart_item.quantity <= 0:
                raise HTTPException(status_code=400, detail="Invalid product quantity")

            product = db.scalar(select(Product).where(Product.id == cart_item.product_id)
                                .with_for_update())
            if not product:
                raise HTTPException(status_code=404,
                                        detail=f"product {cart_item.product_id} not found")

            if product.stock < cart_item.quantity:
                raise HTTPException(status_code=400,
                                        detail=f"insufficient stock for {product.name}")
            product.stock -= cart_item.quantity

            order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    price=product.price,
                    quantity=cart_item.quantity
                )
            db.add(order_item)
            total_amount += product.price * cart_item.quantity

        order.total_amount = total_amount

        for cart_item in cart_items:
            db.delete(cart_item)

        db.commit()

        statement = (select(Order).where(Order.id == order.id).options(
            selectinload(Order.items).selectinload(OrderItem.product)))

        order = db.scalar(statement)
        return order

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="unable to process checkout")



@router.get("/orders",response_model=list[OrderResponse])
def get_orders(current_user: User = Depends(get_current_user),
               db : Session = Depends(get_db)):

    statement = (select(Order).where(Order.user_id == current_user.id).options(
                selectinload(Order.items).selectinload(OrderItem.product))
                .order_by(Order.created_at.desc()))
    orders = db.scalars(statement).all()

    if not orders:
        return []
    return orders


@router.get("/orders/{order_id}",response_model=OrderResponse)
def get_order_by_id(order_id: int,
                    user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    order = db.scalar(select(Order).where(Order.id == order_id,
                    Order.user_id == user.id).options(
        selectinload(Order.items).selectinload(OrderItem.product)))

    if not order:
        raise HTTPException(status_code=404,detail="order not found")

    return order

@router.put("/orders/{order_id}/cancel",response_model=OrderResponse)
def cancel_order(order_id: int,user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    try:
        order = db.scalar(select(Order).where(Order.id == order_id,
                        Order.user_id == user.id).with_for_update())
        if not order:
            raise HTTPException(status_code=404,detail="order not found")

        if order.status != "PENDING":
            raise HTTPException(status_code=403,detail="not allowed")

        order_items = db.scalars(select(OrderItem).
                                 where(OrderItem.order_id == order.id)).all()

        for item in order_items:
            product = db.scalar(select(Product).where(Product.id == item.product_id)
                                .with_for_update())
            if not product:
                raise HTTPException(status_code=404,detail="product not found")
            product.stock += item.quantity

        order.status = "CANCELLED"
        db.commit()

        statement = (select(Order).where(Order.id == order_id).options(
            selectinload(Order.items).selectinload(OrderItem.product)))
        order = db.scalar(statement)

        return order

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="unable to cancel order")




