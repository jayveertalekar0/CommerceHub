from decimal import Decimal
from itertools import product
from typing import List

from fastapi import APIRouter, Depends, HTTPException

from app.models.carts import Cart, CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import CartItemResponse, CartItemCreate, CartItemUpdate, CartResponse, CartProductResponse
from app.security import get_current_user
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select

router = APIRouter(tags=["cart"])

@router.post("/cart/items",response_model=CartItemResponse)
def create_cart_item(data : CartItemCreate,
                     user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):

    product = db.get(Product, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not cart:
        cart = Cart(user_id = user.id)
        db.add(cart)
        db.flush()

    existing_item = db.scalar(select(CartItem).where(
        CartItem.cart_id == cart.id,
        CartItem.product_id == data.product_id,
    ))

    if existing_item:
        existing_item.quantity += data.quantity
        db.commit()
        db.refresh(existing_item)
        return existing_item

    new_item = CartItem(
        cart_id = cart.id,
        product_id = data.product_id,
        quantity = data.quantity
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@router.get("/cart/items")
def get_cart_items(user: User = Depends(get_current_user),
                   db : Session = Depends(get_db)):
    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not cart:
        return CartResponse(
            cart_id = None,
            items = [],
            total_items = 0,
            total_price = Decimal('0.00'),
        )

    results = db.execute(select(CartItem,Product).join(
        Product,CartItem.product_id==Product.id).where(
        CartItem.cart_id == cart.id
    )).all()

    items = []
    total_items = 0
    total_price = Decimal('0.00')

    for cart_item, product in results:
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


@router.put("/cart/items/{item_id}",response_model=CartItemResponse)
def update_cart_item(item_id : int,data : CartItemUpdate,
                     user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not cart:
        raise HTTPException(status_code=404, detail="Item not found")

    cart_item = db.scalar(select(CartItem).
                        where(CartItem.cart_id == cart.id,CartItem.id == item_id))

    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found")

    cart_item.quantity = data.quantity
    db.commit()
    db.refresh(cart_item)

    return cart_item

@router.delete("/cart/items/{item_id}")
def delete_cart_item(item_id : int,user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not cart:
        raise HTTPException(status_code=404, detail="Item not found")

    cart_item = db.scalar(select(CartItem).where(
        CartItem.cart_id == cart.id,
        CartItem.product_id == item_id,
    ))
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(cart_item)
    db.commit()

    return {"message" : "Item deleted"}








