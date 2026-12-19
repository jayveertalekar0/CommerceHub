import math

from dns.entropy import between
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Select, select, func

from app.models.enums import UserRoles
from app.models.product import Product
from app.database import get_db
from sqlalchemy.orm import Session
from typing import List

from app.models.store import Store
from app.models.user import User
from app.schemas.product import ProductResponse, ProductCreate, ProductUpdate
from app.security import get_current_user, required_role

router = APIRouter(tags=["products"])

@router.get("/products")
def get_all_stores(page : int = Query(1,ge=1),
                   limit : int = Query(10,ge=1,le=100),
                   db:Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(Product))
    total_pages= math.ceil(total/limit)
    skip = (page - 1) * limit
    query = Select(Product).offset(skip).limit(limit)
    products = db.execute(query).scalars().all()

    return {
        "total":total,
        "page no":page,
        "limit":limit,
        "total_pages":total_pages,
        "products":products
    }

@router.get("/products/search",response_model=list[ProductResponse])
def search_products(name : str = None,
                    min_price : int = 0,max_price:int = 100000,
                    db : Session = Depends(get_db)):
    query = select(Product)
    if name is not None:
        query = query.where(Product.name.ilike(f"%{name}%"))
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    products = db.scalars(query).all()
    if not products:
        raise HTTPException(status_code=404, detail="Product not found")
    return products

@router.get("/products/sort",response_model=list[ProductResponse])
def sort_products_by_price(order_by : str = "asc",db:Session = Depends(get_db)):
    query = select(Product)
    if order_by == "desc":
        query = query.order_by(Product.price.desc())
    else:
        query = query.order_by(Product.price.asc())
    products = db.scalars(query).all()
    return products


@router.get("/products/filter",response_model=list[ProductResponse])
def filter_products(min_price : int = 0,max_price:int = 10000,
                    db : Session = Depends(get_db)):
    query = select(Product)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)

    products = db.scalars(query).all()
    return products

@router.get("/store/products/{store_id}",response_model=List[ProductResponse])
def get_store_products(store_id : int, db: Session = Depends(get_db)):
    store = db.get(Store, store_id)
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    statement = Select(Product).where(Product.store_id == store_id)
    products = db.execute(statement).scalars().all()
    return products

@router.get("/products/{product_id}" ,response_model=ProductResponse)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    statement = Select(Product).where(Product.id == product_id)
    product = db.execute(statement).scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/products/create",response_model=ProductResponse)
def create_product(store_id : int, product_data : ProductCreate,
                   db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):
    store = db.get(Store, store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")

    if store.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not the owner of the store")

    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        store_id=store_id,
        stock=product_data.stock
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@router.put("/product/{product_id}",response_model=ProductResponse)
def update_product(product_id: int,product_data : ProductUpdate ,
                   db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):

    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    store = db.get(Store, product.store_id)
    if store is None or store.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not the owner of the store")

    update_data = product_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


@router.delete("/product/{product_id}")
def delete_product(product_id:int, db: Session = Depends(get_db),
                   current_user : User = Depends(required_role([UserRoles.SELLER]))):

    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    store = db.get(Store, product.store_id)
    if store is None or store.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not the owner of the store")

    db.delete(product)
    db.commit()
    return {"message" : "Product deleted successfully"}

