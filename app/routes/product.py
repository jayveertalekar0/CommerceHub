from decimal import Decimal

from sqlalchemy.orm import Session
from typing import Literal
from fastapi import APIRouter, Depends, Query
from app.core.security import required_role
from app.models.enums import UserRoles
from app.db.database import get_db
from app.models.user import User
from app.schemas.product import (ProductResponse, ProductCreate,
                                 ProductUpdate, PaginatedProductResponse)
from app.services.product_service import (get_all_products_service, get_store_products_service,
                                          create_product_service, update_product_service,
                                          delete_product_service, get_product_by_id_service)

router = APIRouter(tags=["products"])

@router.get("/products",response_model=PaginatedProductResponse)
def get_all_products(page: int = Query(1, ge=1),
                     limit: int = Query(10, ge=1, le=100),
                     name : str | None = None,
                     min_price : Decimal | None = Query(default=None,ge=0),
                     max_price : Decimal | None = Query(default=None,ge=0),
                     sort_by : Literal["id","price", "name"] = "id",
                     sort_order : Literal["asc", "desc"] = "asc",
                     db: Session = Depends(get_db)):
    products = get_all_products_service(
        limit=limit,
        page=page,
        name=name,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        sort_order=sort_order,
        db=db
    )

    return products


@router.get("/store/products/{store_id}",response_model=PaginatedProductResponse)
def get_store_products(store_id : int,
                       page: int = Query(1, ge=1),
                       limit: int = Query(10, ge=1, le=100),
                       db: Session = Depends(get_db)):
    store_products = get_store_products_service(
        store_id=store_id,
        page=page,
        limit=limit,
        db=db
    )

    return store_products


@router.get("/products/{product_id}" ,response_model=ProductResponse)
def get_product_by_id(product_id: int,
                      db: Session = Depends(get_db)):

    product = get_product_by_id_service(
        product_id=product_id,
        db=db
    )

    return product


@router.post("/products/create",response_model=ProductResponse)
def create_product(store_id : int,
                   product_data : ProductCreate,
                   db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):
    return create_product_service(
        store_id=store_id,
        product_data=product_data,
        current_user=current_user,
        db=db
    )


@router.put("/product/{product_id}",response_model=ProductResponse)
def update_product(product_id: int,
                   product_data : ProductUpdate ,
                   db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):

    return update_product_service(
        product_id=product_id,
        product_data=product_data,
        current_user=current_user,
        db=db
    )


@router.delete("/product/{product_id}")
def delete_product(product_id:int,
                   db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):
    return delete_product_service(
        product_id=product_id,
        current_user=current_user,
        db=db
    )