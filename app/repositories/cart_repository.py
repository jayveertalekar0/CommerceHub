from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.carts import Cart, CartItem
from app.models.product import Product


def get_product(db:Session,
                product_id:int):
    product = db.scalar(select(Product).where(Product.id == product_id))
    return product

def get_cart(db:Session,
             user_id:int):
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id))
    return cart

def get_cart_for_update(db: Session,
                        user_id: int):
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id).with_for_update())
    return cart

def get_cart_item_for_update(db: Session,
                             cart_id:int,
                             product_id:int):
    cart_item = db.scalar(select(CartItem).where(CartItem.cart_id == cart_id,
                                    CartItem.product_id == product_id).with_for_update())
    return cart_item

def get_cart_items(db:Session,
                   cart_id:int):
    cart_items = db.scalars(select(CartItem).where(CartItem.cart_id == cart_id).
                            options(selectinload(CartItem.products))).all()
    return cart_items
