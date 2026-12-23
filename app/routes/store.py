from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Literal
from app.models.enums import UserRoles
from app.models.product import Product
from app.schemas.store import StoreResponse, StoreCreate, StoreUpdate
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.store import Store
from app.models.user import User
from app.security import required_role

router = APIRouter(tags=["store"])

@router.post("/store/create",response_model=StoreResponse)
def create_store(store_data : StoreCreate,
                 db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):
    try:
        new_store = Store(
            name=store_data.name,
            description=store_data.description,
            owner_id=current_user.id
        )
        db.add(new_store)
        db.commit()
        db.refresh(new_store)

        return new_store

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Store already exists")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="unable to create store")


@router.get("/stores",response_model=list[StoreResponse])
def get_all_stores(page : int = Query(default=1,ge=1),
                   limit : int = Query(default=10,gt=0,le=100),
                   sort_by : Literal["name", "id"] = Query(default="id"),
                   sort_order : Literal["desc", "asc"] = Query(default="asc"),
                   db:Session = Depends(get_db)):
    if sort_by == "name":
        sort_column = Store.name
    elif sort_by == "id":
        sort_column = Store.id
    if sort_order == "asc":
        sort_column = sort_column.asc()
    else:
        sort_column = sort_column.desc()

    statement = select(Store).order_by(sort_column).offset((page - 1) * limit).limit(limit)

    stores = db.scalars(statement)

    return stores

@router.get("/user/store/{owner_id}",response_model=list[StoreResponse])
def get_stores_by_owner(owner_id: int,
                        page : int = Query(1,ge=1),
                        limit : int = Query(10,ge=1),
                        sort_by : Literal["id","name"] ="id",
                        sort_order : Literal["asc","desc"] = "asc",
                        db:Session = Depends(get_db),
                        current_user : User = Depends(required_role([UserRoles.SELLER]))):
    if owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="unauthorized")

    if sort_by == "id":
        sort_column = Store.id
    elif sort_by == "name":
        sort_column = Store.name
    if sort_order == "asc":
        sort_column = sort_column.asc()
    else:
        sort_column = sort_column.desc()

    statement = (select(Store).where(Store.owner_id == owner_id).order_by(sort_column).
                 offset((page - 1) * limit).limit(limit))
    stores = db.scalars(statement).all()

    return stores


@router.get("/store/{store_id}",response_model=StoreResponse)
def get_stores_by_store_id(store_id : int, db:Session = Depends(get_db)):
    statement = select(Store).where(Store.id == store_id)
    store_data = db.scalar(statement)

    if not store_data:
        raise HTTPException(status_code=404, detail="Store not found")

    return store_data

@router.put("/store/{store_id}",response_model=StoreResponse)
def update_store(store_id : int, store_data : StoreUpdate,
                 db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):
    try:
        store = db.scalar(select(Store).where(Store.id == store_id).with_for_update())

        if not store:
            raise HTTPException(status_code=404, detail="Store not found")

        if store.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="You are not the owner of the store")

        update_data = store_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(store, field, value)

        db.commit()
        db.refresh(store)

        return store

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Store already exists")

@router.delete("/store/{store_id}",response_model=StoreResponse)
def delete_store(store_id : int, db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):
    try:
        store = db.scalar(select(Store).where(Store.id == store_id).with_for_update())

        if not store:
            raise HTTPException(status_code=404, detail="Store not found")

        if store.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="You are not the owner of the store")

        products_exist = db.scalar(select(Product.id).where(Product.store_id == store_id).limit(1))

        if products_exist:
            raise HTTPException(status_code=409, detail="Product already exists")

        db.delete(store)
        db.commit()
        return {"message":"Store deleted successfully"}

    except HTTPException:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Store already exists")



