from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

from app.db.session import get_db


router = APIRouter()


@router.get("/")
async def root():
    return {
        "message": "Welcome to CommerceHub API",
        "status": "running",
        "version": "0.1.0",
    }


@router.get("/database")
def database_health_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))
    value = result.scalar()

    return {
        "database": "connected",
        "result": value,
    }