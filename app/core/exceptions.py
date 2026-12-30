from fastapi import Request
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from app.core.logging import logger

async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        {"detail": exc.detail},
        headers=exc.headers ,
        status_code=exc.status_code
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": jsonable_encoder(exc.errors())}
    )

async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s",
                     request.method,
                     request.url.path,
                     exc_info=exc)

    return JSONResponse(
        status_code=500,
        content={
            "detail":"Internal Server Error"
        }
    )