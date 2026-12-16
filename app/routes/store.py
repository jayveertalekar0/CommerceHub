from fastapi import APIRouter, Depends, HTTPException
from app.schemas.store import StoreResponse, StoreCreate, StoreUpdate
from sqlalchemy.orm import Session
from sqlalchemy import Select
from app.database import get_db
from app.models.store import Store
from app.models.user import User

router = APIRouter(tags=["store"])

@router.post("/stores/test",response_model=StoreResponse)
def create_store(store_data : StoreCreate, owner_id : int
                 ,db:Session = Depends(get_db)):
    statement = Select(User).where(User.id == owner_id)
    user = db.execute(statement).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    if store_data.name in user.stores:
        raise HTTPException(status_code=409, detail="store already exists")
    new_store = Store(
        name=store_data.name,
        description=store_data.description,
        owner_id=owner_id
    )
    db.add(new_store)
    db.commit()
    db.refresh(new_store)

    return new_store

@router.get("/stores",response_model=list[StoreResponse])
def get_all_stores(db:Session = Depends(get_db)):
    stores = db.query(Store).all()
    if not stores:
        raise HTTPException(status_code=404, detail="No stores found")
    return stores

@router.get("/user/store/{owner_id}",response_model=list[StoreResponse])
def get_stores_by_owner(owner_id: int, db:Session = Depends(get_db)):
    statement = Select(Store).where(Store.owner_id == owner_id)
    user_store = db.execute(statement).scalars().all()

    if not user_store:
        raise HTTPException(status_code=404, detail="User not found")

    return user_store


@router.get("/store/{store_id}",response_model=StoreResponse)
def get_stores_by_store_id(store_id : int, db:Session = Depends(get_db)):
    statement = Select(Store).where(Store.id == store_id)
    store_data = db.execute(statement).scalar_one_or_none()

    if not store_data:
        raise HTTPException(status_code=404, detail="Store not found")

    return store_data

@router.put("/store/{store_id}",response_model=StoreResponse)
def update_store(store_id : int, store_data : StoreUpdate,
                 db:Session = Depends(get_db)):

    statement = Select(Store).where(Store.id == store_id)
    store = db.execute(statement).scalar_one_or_none()

    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    update_data = store_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(store, field, value)

    db.commit()
    db.refresh(store)

    return store

@router.delete("/store/{store_id}",response_model=StoreResponse)
def delete_store(store_id : int, db:Session = Depends(get_db)):
    statement = Select(Store).where(Store.id == store_id)
    store = db.execute(statement).scalar_one_or_none()

    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    db.delete(store)
    db.commit()
    return "Store deleted successfully"

