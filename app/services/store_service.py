
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.models.store import Store
from app.models.user import User
from app.schemas.store import StoreCreate, StoreUpdate

from app.repositories.store_repository import ( create_store_repo,
                                                get_all_stores_repo,
                                                get_stores_by_owner_repo,
                                                get_store_by_id_repo,
                                                get_store_for_update_repo,
                                                product_exists_in_store_repo)


def create_store_service(
                        store_data: StoreCreate,
                        current_user: User,
                        db: Session,
):
    try:
        new_store = Store(
            name=store_data.name,
            description=store_data.description,
            owner_id=current_user.id,
        )

        create_store_repo(db, new_store)

        db.commit()
        db.refresh(new_store)

        return new_store

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Store already exists",
        )

    except Exception:
        db.rollback()
        logger.exception("Unable to create store")
        raise HTTPException(
            status_code=500,
            detail="unable to create store",
        )


def get_all_stores_service(
                            page: int,
                            limit: int,
                            sort_by: str,
                            sort_order: str,
                            db: Session,
):
    return get_all_stores_repo(
        db=db,
        sort_by=sort_by,
        sort_order=sort_order,
        offset=(page - 1) * limit,
        limit=limit,
    )


def get_stores_by_owner_service(
                                owner_id: int,
                                page: int,
                                limit: int,
                                sort_by: str,
                                sort_order: str,
                                current_user: User,
                                db: Session,
):
    if owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="unauthorized",
        )

    return get_stores_by_owner_repo(
        db=db,
        owner_id=owner_id,
        sort_by=sort_by,
        sort_order=sort_order,
        offset=(page - 1) * limit,
        limit=limit,
    )


def get_store_by_id_service(store_id: int, db: Session):
    store = get_store_by_id_repo(db, store_id)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found",
        )

    return store


def update_store_service(
                        store_id: int,
                        store_data: StoreUpdate,
                        current_user: User,
                        db: Session,
):
    try:
        store = get_store_for_update_repo(db, store_id)

        if not store:
            raise HTTPException(
                status_code=404,
                detail="Store not found",
            )

        if store.owner_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You are not the owner of the store",
            )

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
        raise HTTPException(
            status_code=409,
            detail="Store already exists",
        )

    except Exception:
        db.rollback()
        logger.exception("Unable to update store")
        raise HTTPException(
            status_code=500,
            detail="unable to update store",
        )


def delete_store_service(
                        store_id: int,
                        current_user: User,
                        db: Session,
):
    try:
        store = get_store_for_update_repo(db, store_id)

        if not store:
            raise HTTPException(
                status_code=404,
                detail="Store not found",
            )

        if store.owner_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You are not the owner of the store",
            )

        if product_exists_in_store_repo(db, store_id):
            raise HTTPException(
                status_code=409,
                detail="product already exists",
            )

        db.delete(store)
        db.commit()

        return {"message": "Store deleted successfully"}

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Store already exists",
        )

    except Exception:
        db.rollback()
        logger.exception("Unable to delete store")
        raise HTTPException(
            status_code=500,
            detail="unable to delete store",
        )
