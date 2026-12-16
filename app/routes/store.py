from fastapi import APIRouter, Depends, HTTPException

from app.models.enums import UserRoles
from app.schemas.store import StoreResponse, StoreCreate, StoreUpdate
from sqlalchemy.orm import Session
from sqlalchemy import Select
from app.database import get_db
from app.models.store import Store
from app.models.user import User
from app.security import required_role

router = APIRouter(tags=["store"])

@router.post("/store/create",response_model=StoreResponse)
def create_store(store_data : StoreCreate,
                 db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):

    new_store = Store(
        name=store_data.name,
        description=store_data.description,
        owner_id=current_user.id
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
def get_stores_by_owner(owner_id: int, db:Session = Depends(get_db),
                        current_user : User = Depends(required_role([UserRoles.SELLER]))):
    if owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="unauthorized")
    statement = db.query(Store).filter(Store.owner_id == owner_id)
    user_store = db.execute(statement).scalars().all()

    if not user_store:
        raise HTTPException(status_code=404, detail="No stores found")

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
                 db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):
    store = db.get(Store, store_id)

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

@router.delete("/store/{store_id}",response_model=StoreResponse)
def delete_store(store_id : int, db:Session = Depends(get_db),
                 current_user : User = Depends(required_role([UserRoles.SELLER]))):
    store = db.get(Store, store_id)

    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    if store.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not the owner of the store")

    db.delete(store)
    db.commit()
    return {"message":"Store deleted successfully"}

