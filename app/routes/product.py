from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Select
from app.models.product import Product
from app.database import get_db
from sqlalchemy.orm import Session
from typing import List

from app.models.store import Store
from app.models.user import User
from app.schemas.product import ProductResponse, ProductCreate, ProductUpdate

router = APIRouter(tags=["products"])

@router.get("/products",response_model=list[ProductResponse])
def get_all_stores(db:Session = Depends(get_db)):
    products = db.query(Product).all()
    if not products:
        raise HTTPException(status_code=404, detail="Product not found")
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

@router.post("/products/test",response_model=ProductResponse)
def create_product(store_id : int,
                   product : ProductCreate,
                   db: Session = Depends(get_db)):

    store = db.get(Store,store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")

    new_product = Product(
        name=product.name,
        description=product.description,
        price=product.price,
        store_id=store_id
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@router.put("/product/{product_id}",response_model=ProductResponse)
def update_product(product_id: int,product_data : ProductUpdate ,
                   db: Session = Depends(get_db)):
    statement = Select(Product).where(Product.id == product_id)
    product = db.execute(statement).scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


@router.delete("/product/{product_id}")
def delete_product(product_id:int, db: Session = Depends(get_db)):

    product = db.query(Product).where(Product.id == product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return "Product deleted successfully"


