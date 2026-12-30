from fastapi import APIRouter, Depends

from app.models.user import User
from app.schemas.cart import (CartItemResponse,
                              CartItemCreate,
                              CartItemUpdate,
                              CartResponse)
from app.core.security import get_current_user
from app.db.database import get_db
from sqlalchemy.orm import Session

from app.services.cart_service import (create_cart_item_service,
                                       get_cart_items_service,
                                       update_cart_item_service,
                                       delete_cart_item_service)

router = APIRouter(tags=["cart"])

@router.post("/cart/items",response_model=CartItemResponse)
def create_cart_item(data : CartItemCreate,
                     current_user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    return create_cart_item_service(
        data=data,
        current_user=current_user,
        db=db
    )


@router.get("/cart/items",response_model=CartResponse)
def get_cart_items_of_user(current_user: User = Depends(get_current_user),
                   db : Session = Depends(get_db)):
    return get_cart_items_service(db=db,
                                  current_user=current_user)


@router.put("/cart/items/{product_id}",response_model=CartItemResponse)
def update_cart_item(product_id : int,data : CartItemUpdate,
                     user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    return update_cart_item_service(
        product_id=product_id,
        data=data,
        current_user=user,
        db=db
    )

@router.delete("/cart/items/{product_id}")
def delete_cart_item(product_id : int,
                     user : User = Depends(get_current_user),
                     db : Session = Depends(get_db)):
    return delete_cart_item_service(
        product_id=product_id,
        current_user=user,
        db=db
    )






