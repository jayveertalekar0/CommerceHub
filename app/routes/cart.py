from decimal import Decimal
from sqlite3 import IntegrityError

from fastapi import APIRouter, Depends, HTTPException
from app.models.carts import Cart, CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import CartItemResponse, CartItemCreate, CartItemUpdate, CartResponse, CartProductResponse
from app.security import get_current_user
from app.database import get_db
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

router = APIRouter(tags=["cart"])

@router.post("/cart/items",response_model=CartItemResponse)
def create_cart_item(data : CartItemCreate,
                     current_user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    try:
        if data.quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity must be greater than 0")

        product = db.get(Product, data.product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        cart = db.scalar(select(Cart).where(Cart.user_id == current_user.id).with_for_update())
        if not cart:
            cart = Cart(user_id = current_user.id)
            db.add(cart)
            try:
                db.flush()
            except IntegrityError:
                db.rollback()

            cart = db.scalar(select(Cart).where(Cart.user_id == current_user.id)
                                 .with_for_update())
            if not cart:
                raise

        existing_item = db.scalar(select(CartItem).where(
                CartItem.cart_id == cart.id,
                CartItem.product_id == data.product_id,
            ).with_for_update())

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
    except Exception as e:
        db.rollback()
        print("create cart item error: ",repr(e))
        raise HTTPException(status_code=500, detail="unable to add product to cart")


@router.get("/cart/items",response_model=CartResponse)
def get_cart_items(current_user: User = Depends(get_current_user),
                   db : Session = Depends(get_db)):
    cart = db.scalar(select(Cart).where(Cart.user_id == current_user.id))
    if not cart:
        return CartResponse(
            cart_id = None,
            items = [],
            total_items = 0,
            total_price = Decimal('0.00'),
        )

    statement = (select(CartItem).where(CartItem.cart_id == cart.id).options(
        selectinload(CartItem.products)))
    cart_items = db.scalars(statement).all()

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

@router.put("/cart/items/{item_id}",response_model=CartItemResponse)
def update_cart_item(item_id : int,data : CartItemUpdate,
                     user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    try:
        if data.quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity must be greater than 0")

        cart = db.scalar(select(Cart).where(Cart.user_id == user.id).with_for_update())
        if not cart:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id,
                                                CartItem.product_id == item_id).with_for_update())
        if not cart_item:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item.quantity = data.quantity
        db.commit()
        db.refresh(cart_item)

        return cart_item

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print("update cart item error: ",repr(e))
        raise HTTPException(status_code=500, detail="unable to update cart item")

@router.delete("/cart/items/{item_id}")
def delete_cart_item(item_id : int,user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    try:
        cart = db.scalar(select(Cart).where(Cart.user_id == user.id).with_for_update())
        if not cart:
            raise HTTPException(status_code=404, detail="Item not found")

        cart_item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id,
                            CartItem.product_id == item_id).with_for_update())
        if not cart_item:
            raise HTTPException(status_code=404, detail="Item not found")

        db.delete(cart_item)
        db.commit()

        return {"message" : "Cart Item Deleted Successfully"}

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print("delete cart item error: ",repr(e))
        raise HTTPException(status_code=500, detail="unable to delete cart item")








