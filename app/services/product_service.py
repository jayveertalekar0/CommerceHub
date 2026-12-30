from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.core.logging import logger
from app.models.product import Product
from app.models.user import User
from app.schemas.product import  ProductCreate,ProductUpdate
from app.repositories.product_repository import (get_product_by_id_repo,get_all_products_repo,
                                                 get_store_by_id_repo,get_products_by_store_repo,
                                                 get_product_for_update_by_owner_repo,
                                                 product_has_cart_items_repo,
                                                 product_has_order_items_repo)


def get_all_products_service(page : int,
                   limit : int,
                   name : str | None,
                   min_price : Decimal | None,
                   max_price : Decimal | None,
                   sort_by : str,
                   sort_order : str,
                   db:Session):
    filters = []

    if name is not None:
        name = name.strip()
        if not name:
            raise HTTPException(status_code=400, detail="Product name cannot be empty")

        filters.append(Product.name.ilike(f"%{name}%"))

    if min_price is not None:
        filters.append(Product.price >= min_price)

    if max_price is not None:
        filters.append(Product.price <= max_price)

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(status_code=400, detail="Minimum price cannot exceed maximum price")

    total , products = get_all_products_repo(
       db=db,
       filters=filters,
       sort_by=sort_by,
       sort_order=sort_order,
       offset=(page-1) * limit,
       limit=limit
   )

    total_pages = (total + limit - 1) // limit

    return {
        "total":total,
        "page":page,
        "limit":limit,
        "total_pages":total_pages,
        "products":products
    }


def get_store_products_service(store_id : int,
                        page : int,
                        limit : int,
                        db : Session):

    store = get_store_by_id_repo(db,store_id)

    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")

    total, products = get_products_by_store_repo(
        db=db,
        store_id=store_id,
        offset=(page-1) * limit,
        limit=limit
    )

    total_pages = (total + limit - 1) // limit

    return {
        "total":total,
        "page":page,
        "limit":limit,
        "total_pages":total_pages,
        "products":products
    }


def get_product_by_id_service(product_id : int,
                              db : Session):

    product = get_product_by_id_repo(db=db,product_id=product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


def create_product_service(store_id : int,
                product_data : ProductCreate,
                current_user : User,
                db : Session):
    try:
        store = get_store_by_id_repo(db,store_id)

        if store is None:
            raise HTTPException(status_code=404, detail="Store not found")

        if store.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="You are not the owner of the store")

        new_product = Product(
            name = product_data.name,
            description = product_data.description,
            price = product_data.price,
            store_id=store_id,
            stock=product_data.stock
        )

        db.add(new_product)
        db.commit()
        db.refresh(new_product)

        return new_product

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Failed to create new product")
        raise HTTPException(status_code=500, detail="Failed to create new product")


def update_product_service(product_id : int,
                           product_data : ProductUpdate,
                           current_user : User,
                           db : Session):
    try:
        product = get_product_for_update_by_owner_repo(db=db,product_id=product_id,
                                                  owner_id=current_user.id)
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        update_data = product_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(product, field, value)

        db.commit()
        db.refresh(product)

        return product

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        logger.exception("Product update integrity error")
        raise HTTPException(status_code=409,detail="unable to update product due to data conflict")

    except Exception:
        db.rollback()
        logger.exception("Failed to update product")
        raise HTTPException(status_code=500, detail="Failed to update product")


def delete_product_service(product_id : int,
                           current_user : User,
                           db : Session):
    try:
        product = get_product_for_update_by_owner_repo(
            db=db,
            product_id=product_id,
            owner_id=current_user.id)

        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        if product_has_order_items_repo(db=db,product_id=product_id):
            raise HTTPException(status_code=409,
                                detail="cannot delete product associated with existing order")

        if product_has_cart_items_repo(db=db,product_id=product_id):
            raise HTTPException(status_code=409,
                                detail="cannot delete product currently present in the cart")

        db.delete(product)
        db.commit()

        return {"message" : "Product deleted successfully"}

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        logger.exception("Product deletion integrity error")
        raise HTTPException(status_code=409,
                            detail="unable to delete product because it is referenced by other records")

    except Exception:
        db.rollback()
        logger.exception("Failed to delete product")
        raise HTTPException(status_code=500, detail="Failed to delete product")















