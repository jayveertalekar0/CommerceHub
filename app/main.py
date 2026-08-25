from app.api.v1.endpoints import user
from fastapi import FastAPI
from app.api.v1.router import api_router

app = FastAPI(
    title="CommerceHub API",
    description="Multi-vendor Marketplace backend API",
    version="0.1.0",
)
app.include_router(api_router)
app.include_router(user.router)

