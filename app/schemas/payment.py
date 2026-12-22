from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PaymentResponse(BaseModel):
    id : int
    order_id : int
    amount : Decimal
    status : str
    payment_method : str | None
    gateway_payment_id : str | None
    created_at : datetime
    updated_at : datetime

    ConfigDict(from_attributes=True)

class PaymentVerificationRequest(BaseModel):
    razorpay_payment_id : str
    razorpay_order_id : str
    razorpay_signature : str
