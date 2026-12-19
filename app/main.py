import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from sqlalchemy import text

from app.database import get_db
from sqlalchemy.orm import Session

from app.routes.users import router as users_router
from app.routes.store import router as store_router
from app.routes.product import router as product_router
from app.routes.cart import router as cart_router
from app.routes.order import router as order_router
from app.routes.seller import router as seller_router


load_dotenv()

Title = os.getenv("PROJECT_NAME")

app = FastAPI(title=Title)

app.include_router(users_router)
app.include_router(store_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(seller_router)


@app.get("/health",status_code=200)
def health_check():
    return {
        "status": "Commerce Hub backend is running"
    }

@app.get("/",status_code=200)
def home():
    return {
        "message": "welcome to the Commerce Hub backend"
    }

@app.get("/db-check")
def db_check(db : Session = Depends(get_db)):
    db_name = db.execute(text("SELECT current_database()"))

    return {
        "status": "Database backend is running",
        "name" : db_name.scalar_one()
    }









