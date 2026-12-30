from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.core.logging import logger
from app.models.carts import Cart, CartItem
from app.models.user import User
from app.schemas.cart import (CartItemCreate,
                              CartItemUpdate,
                              CartResponse,
                              CartProductResponse)
from app.repositories.cart_repository import (get_product,
                                              get_cart,
                                              get_cart_items,
                                              get_cart_for_update,
                                              get_cart_item_for_update)
from sqlalchemy.orm import Session


def create_cart_item_service(data: CartItemCreate,
                             current_user : User,
                             db : Session):
    try:
        if data.quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity must be greater than 0")

        product = get_product(db,data.product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        cart = get_cart_for_update(db=db,
                        user_id=current_user.id)
        if not cart:
            cart = Cart(user_id = current_user.id)
            db.add(cart)
            try:
                db.flush()
            except IntegrityError:
                db.rollback()

                cart = get_cart_for_update(db=db,
                                user_id=current_user.id)
                if not cart:
                    raise HTTPException(status_code=500, detail="unable to create or retrieve cart")

        existing_item = get_cart_item_for_update(db=db,cart_id=cart.id,
                                                 product_id=data.product_id)

        if existing_item:

            existing_item.quantity += data.quantity
            cart_item = existing_item
        else:
            cart_item = CartItem(
            cart_id = cart.id,
            product_id = data.product_id,
            quantity = data.quantity)

            db.add(cart_item)

        db.commit()
        db.refresh(cart_item)
        return cart_item

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("Failed to create cart item")
        raise HTTPException(status_code=500, detail="unable to add product to cart")


def get_cart_items_service(current_user: User,
                           db : Session):
    cart = get_cart(db=db,
                user_id=current_user.id)
    if not cart:
        return CartResponse(
            cart_id = None,
            items = [],
            total_items = 0,
            total_price = Decimal('0.00'),
        )

    cart_items = get_cart_items(db=db,
                                cart_id=cart.id)

    items = []
    total_items = 0
    total_price = Decimal('0.00')

    for cart_item in cart_items:

        product = cart_item.products

        subtotal = product.price * cart_item.quantity

        items.append(CartProductResponse(
            product_id=product.id,
            product_name=product.name,
            price=Decimal(product.price),
            quantity=cart_item.quantity,
            subtotal=subtotal,
        ))

        total_items += cart_item.quantity
        total_price += subtotal

    return CartResponse(
        cart_id = cart.id,
        items = items,
        total_items = total_items,
        total_price = total_price,
    )

def update_cart_item_service(product_id : int,
                             data : CartItemUpdate,
                             current_user : User,
                             db: Session):
    try:
        if data.quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity must be greater than 0")

        cart = get_cart_for_update(db=db,
                                   user_id=current_user.id)
        if not cart:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item = get_cart_item_for_update(db=db,
                                             cart_id=cart.id,
                                             product_id=product_id)
        if not cart_item:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item.quantity = data.quantity
        db.commit()
        db.refresh(cart_item)

        return cart_item

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("Failed to update cart item")
        raise HTTPException(status_code=500, detail="unable to update cart item")


def delete_cart_item_service(product_id : int,
                             current_user : User,
                             db: Session):
    try:
        cart = get_cart_for_update(db=db,
                        user_id=current_user.id)
        if not cart:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item = get_cart_item_for_update(db=db,
                                             cart_id=cart.id,
                                             product_id=product_id)
        if not cart_item:
            raise HTTPException(status_code=404, detail="Item not found")

        db.delete(cart_item)
        db.commit()

        return {"message" : "Cart Item Deleted Successfully"}

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("Failed to delete cart item")
        raise HTTPException(status_code=500, detail="unable to delete cart item")

