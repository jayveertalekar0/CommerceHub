from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.orders import Order


def get_order_for_update(db : Session, order_id: int):
    order = (db.query(Order).filter(Order.id == order_id)
             .with_for_update().first())
    return order


def get_successful_payment(db : Session, order_id: int):
    payment = (db.query(Payment).filter(Payment.order_id == order_id,
                                        Payment.status == "SUCCESS").first())
    return payment


def get_pending_payment(db : Session, order_id: int):
    payment = (db.query(Payment).filter(Payment.order_id == order_id,
                                Payment.status.in_(["PENDING","PROCESSING"])).first())
    return payment


def get_payment_by_gateway_order_id(db : Session, gateway_order_id: str):
    payment = (db.query(Payment).filter(Payment.gateway_order_id == gateway_order_id)
               .with_for_update().first())
    return payment