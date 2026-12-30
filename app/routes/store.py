
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.security import required_role
from app.models.enums import UserRoles
from app.models.user import User

from app.schemas.store import ( StoreCreate,
                                StoreUpdate,
                                StoreResponse)

from app.services.store_service import (create_store_service,
                                        get_all_stores_service,
                                        get_stores_by_owner_service,
                                        get_store_by_id_service,
                                        update_store_service,
                                        delete_store_service)


router = APIRouter(tags=["stores"])


@router.post(path="/store/create", response_model=StoreResponse)
def create_store(
    store_data: StoreCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(required_role([UserRoles.SELLER])),
):
    return create_store_service(
        store_data=store_data,
        current_user=current_user,
        db=db)


@router.get(path="/stores", response_model=list[StoreResponse])
def get_all_stores(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, gt=0, le=100),
    sort_by: Literal["name", "id"] = Query(default="id"),
    sort_order: Literal["desc", "asc"] = Query(default="asc"),
    db: Session = Depends(get_db),
):
    return get_all_stores_service(
        page=page,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
        db=db
    )


@router.get(path="/user/store/{owner_id}",response_model=list[StoreResponse],
)
def get_stores_by_owner(
    owner_id: int,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1),
    sort_by: Literal["id", "name"] = Query(default="id"),
    sort_order: Literal["asc", "desc"] = Query(default="asc"),
    db: Session = Depends(get_db),
    current_user: User = Depends(required_role([UserRoles.SELLER])),
):
    return get_stores_by_owner_service(
        owner_id=owner_id,
        page=page,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
        current_user=current_user,
        db=db,
    )


@router.get(path="/store/{store_id}", response_model=StoreResponse)
def get_store_by_id(
    store_id: int,
    db: Session = Depends(get_db),
):
    return get_store_by_id_service(
        store_id=store_id,
        db=db)


@router.put(path="/store/{store_id}", response_model=StoreResponse)
def update_store(
    store_id: int,
    store_data: StoreUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(required_role([UserRoles.SELLER])),
):
    return update_store_service(
        store_id=store_id,
        store_data=store_data,
        current_user=current_user,
        db=db
    )


@router.delete(path="/store/{store_id}",response_model=dict[str, str],
)
def delete_store(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(required_role([UserRoles.SELLER])),
):
    return delete_store_service(
        store_id=store_id,
        current_user=current_user,
        db=db)
