from fastapi import Depends, APIRouter,Request
from sqlalchemy.orm import Session
from app.models.enums import UserRoles
from app.models.user import User
from app.db.database import get_db
from app.services.payment_service import (create_razorpay_payment,
                                          verify_razorpay_payment,process_razorpay_webhook)
from app.schemas.payment import PaymentVerificationRequest
from app.core.security import required_role


router = APIRouter(tags=["payment"])


@router.post("/payments/order/{order_id}/razorpay")
def create_payment(order_id: int,
                   db: Session = Depends(get_db),
                   current_user: User = Depends(required_role([UserRoles.CUSTOMER]))):

    return create_razorpay_payment(order_id=order_id,
                                   db=db,
                                   current_user=current_user)


@router.post("/payments/verify/razorpay")
def verify_payment(request: PaymentVerificationRequest,
                            current_user: User = Depends(required_role([UserRoles.CUSTOMER])),
                            db: Session = Depends(get_db)):

    return verify_razorpay_payment(request=request,
                                   current_user=current_user,
                                   db=db)


@router.post("/payments/webhook/razorpay")
async def razorpay_webhook(request: Request,
                           db: Session = Depends(get_db)):

    payload = await request.body()
    signature = request.headers.get("X-Razorpay-Signature")

    return process_razorpay_webhook(
        payload=payload,
        signature=signature,
        db=db)




