import json
from fastapi import Depends, APIRouter, HTTPException, Request
from sqlalchemy.orm import Session
import razorpay
from razorpay.errors import GatewayError, BadRequestError, ServerError, SignatureVerificationError
from app.models.enums import UserRoles
from app.models.orders import Order
from app.models.payment import Payment
from app.models.user import User
from app.database import get_db
from app.schemas.payment import PaymentVerificationRequest
from app.security import required_role
import os

from dotenv import load_dotenv

load_dotenv()

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")
RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET")

if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
    raise ValueError("Razorpay credentials are not configured")

client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID.strip(), RAZORPAY_KEY_SECRET.strip())
)


router = APIRouter(tags=["payment"])

@router.post("/payments/order/{order_id}/razorpay")
def create_payment(order_id: int,db: Session = Depends(get_db),
    current_user: User = Depends(required_role([UserRoles.CUSTOMER]))):

    try:
        order = db.query(Order).filter(Order.id == order_id).with_for_update().first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if order.user_id != current_user.id:
            raise HTTPException(status_code=403,detail="You are not authorized to perform this action")

        if order.status != "PENDING":
            raise HTTPException(status_code=400,detail="Order is not eligible for payment")

        successful_payment = (db.query(Payment).filter(Payment.order_id == order.id,
                Payment.status == "SUCCESS").first())

        if successful_payment:
            raise HTTPException(status_code=400,detail="Payment already completed")

        existing_payment = (db.query(Payment).filter(Payment.order_id == order.id,
                Payment.status.in_(["PENDING", "PROCESSING"])).first())

        if existing_payment and existing_payment.gateway_order_id:
            db.rollback()
            return {
                "payment_id": existing_payment.id,
                "razorpay_order_id": existing_payment.gateway_order_id,
                "razorpay_key_id": RAZORPAY_KEY_ID,
                "amount": int(existing_payment.amount * 100),
                "currency": "INR"
            }

        if existing_payment:
            payment = existing_payment
        else:
            payment = Payment(
                order_id=order.id,
                amount=order.total_amount,
                status="PENDING"
            )

            db.add(payment)
            db.flush()

        amount_in_paise = int(order.total_amount * 100)

        try:
            razorpay_order = client.order.create({
            "amount": amount_in_paise,
            "currency": "INR",
            "receipt": f"commercehub_{payment.id}"
            })

        except (BadRequestError, GatewayError, ServerError) as e:
            db.rollback()
            raise HTTPException(status_code=502,detail="Unable to create Razorpay order")

        payment.gateway_order_id = razorpay_order["id"]

        try:
            db.commit()
            db.refresh(payment)

        except Exception:
            db.rollback()
            raise HTTPException(status_code=500,detail="Unable to save payment details")

        return {
        "payment_id": payment.id,
        "razorpay_order_id": razorpay_order["id"],
        "razorpay_key_id": RAZORPAY_KEY_ID,
        "amount": razorpay_order["amount"],
        "currency": razorpay_order["currency"]
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="Unable to process payment details")

@router.post("/payments/verify/razorpay")
def verify_payment(
    request: PaymentVerificationRequest,
    current_user: User = Depends(required_role([UserRoles.CUSTOMER])),
    db: Session = Depends(get_db)):

    payment = (db.query(Payment).filter(Payment.gateway_order_id == request.razorpay_order_id)
        .with_for_update().first())
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    order = (db.query(Order).filter(Order.id == payment.order_id).with_for_update().first())
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.user_id != current_user.id:
        raise HTTPException(status_code=403,detail="You are not authorized to perform this action")

    if order.status != "PENDING":
        raise HTTPException(status_code=400,detail="Order is not eligible for payment")

    if payment.status == "SUCCESS":
        if payment.gateway_payment_id == request.razorpay_payment_id:
            return {
                "message": "Payment already verified",
                "payment_id": payment.id,
                "status": payment.status
            }
        raise HTTPException(status_code=400, detail="Payment already completed")

    if payment.status == "FAILED":
        raise HTTPException(status_code=400, detail="Payment failed")

    if payment.status not in ["PENDING", "PROCESSING"]:
        raise HTTPException(status_code=400, detail="Payment status not supported")

    if (payment.gateway_payment_id and payment.gateway_payment_id != request.razorpay_payment_id):
        raise HTTPException(status_code=400, detail="Payment ID mismatch")

    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": request.razorpay_order_id,
            "razorpay_payment_id": request.razorpay_payment_id,
            "razorpay_signature": request.razorpay_signature
        })

    except SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    payment.gateway_payment_id = request.razorpay_payment_id
    payment.status = "SUCCESS"
    order.status = "PAID"

    try:
        db.commit()
        db.refresh(payment)
        db.refresh(order)

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="Unable to update payment")

    return {
        "message": "Payment verified successfully",
        "payment_id": payment.id,
        "payment_status": payment.status,
        "order_id": order.id,
        "order_status": order.status
    }

@router.post("/payments/webhook/razorpay")
async def razorpay_webhook(request: Request,db: Session = Depends(get_db)):

    payload = await request.body()
    signature = request.headers.get("X-Razorpay-Signature")
    if not signature:
        raise HTTPException(status_code=400,detail="Missing Razorpay webhook signature")

    try:
        client.utility.verify_webhook_signature(
            payload.decode("utf-8"),
            signature,
            RAZORPAY_WEBHOOK_SECRET
        )

    except SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    try:
        event_data = json.loads(payload)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid payload")

    event = event_data.get("event")

    if event not in ["payment.captured", "payment.failed"]:
        return {
            "message":"Event ignored"
        }

    payment_entity = (
        event_data.get("payload", {})
        .get("payment", {})
        .get("entity", {})
    )

    gateway_payment_id = payment_entity.get("id")
    gateway_order_id = payment_entity.get("order_id")

    if not gateway_payment_id or not gateway_order_id:
        raise HTTPException(status_code=400,detail="Missing payment or order ID")

    try:
        payment = (db.query(Payment).filter(Payment.gateway_order_id == gateway_order_id)
                       .with_for_update().first())
        if not payment:
            raise HTTPException(status_code=404,detail="CommerceHub payment not found")

        gateway_amount = payment_entity.get("amount")
        gateway_currency = payment_entity.get("currency")

        expected_amount = int(payment.amount * 100)

        if gateway_amount != expected_amount:
            raise HTTPException(status_code=400,detail="Payment amount mismatch")

        if gateway_currency != "INR":
            raise HTTPException(status_code=400,detail="Invalid payment currency")

        order = db.query(Order).filter(Order.id == payment.order_id).with_for_update().first()
        if not order:
            raise HTTPException(status_code=404,detail="Associated order not found")

        if payment.status == "SUCCESS":
            if (event == "payment.captured" and payment.gateway_payment_id == gateway_payment_id):
                db.rollback()
                return {"message": "webhook already processed",
                        "payment_status": payment.status,
                        "order_status": order.status
                    }
            if event == "payment.failed":
                db.rollback()
                return {"message": "payment already successful",
                    "payment_status": payment.status
                    }
            raise HTTPException(status_code=400,detail="Payment ID mismatch")

        if payment.status == "FAILED" and event == "payment.failed":
            db.rollback()
            return {
                "message": "Webhook already processed",
                    "payment_status": payment.status,
                    "order_status": order.status
                }

        if event == "payment.captured":
            if (payment.gateway_payment_id and payment.gateway_payment_id != gateway_payment_id):
                raise HTTPException(status_code=400,detail="Payment ID mismatch")

            payment.gateway_payment_id = gateway_payment_id
            payment.status = "SUCCESS"
            if order.status == "PENDING":
                order.status = "PAID"
            elif order.status =="CANCELLED":
                pass

        elif event == "payment.failed":
            payment.gateway_payment_id = (gateway_payment_id or payment.gateway_payment_id)
            payment.status = "FAILED"

        db.commit()

        return {
            "message": "Webhook successfully processed",
            "event" : event,
            "payment_id": payment.id,
            "payment_status": payment.status,
            "order_status": order.status
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500,detail="Unable to process webhook")



