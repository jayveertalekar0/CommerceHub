from sqlalchemy import ForeignKey, Numeric, CheckConstraint
from decimal import Decimal
from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from app.models.payment import Payment


class Order(Base):
    __tablename__ = "orders"

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id : Mapped[int] = mapped_column(ForeignKey('users.id'),nullable=False)
    total_amount : Mapped[Decimal] = mapped_column(Numeric(10,2),
                                                   nullable=False)
    status : Mapped[str] = mapped_column(server_default="PENDING")
    created_at : Mapped[datetime] = mapped_column(default=lambda:datetime.now(timezone.utc),
                                                  nullable=False)

    user : Mapped["User"] = relationship(back_populates="orders")
    items : Mapped[list["OrderItem"]] = relationship(back_populates="order",
                                                     cascade="all, delete-orphan")
    payments : Mapped[list["Payment"]] = relationship(back_populates="order",cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("total_amount >= 0",
                        name="check_total_amount_greater_zero"),

    )


class OrderItem(Base):
    __tablename__ = "orderitems"

    id : Mapped[int] = mapped_column(primary_key=True)
    order_id : Mapped[int] = mapped_column(ForeignKey('orders.id'),nullable=False)
    product_id : Mapped[int] = mapped_column(ForeignKey('products.id'),nullable=False)
    product_name : Mapped[str] = mapped_column(nullable=False)
    price : Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    quantity : Mapped[int] = mapped_column(nullable=False)
    status : Mapped[str] = mapped_column(server_default="PENDING",
                                         default="PENDING",nullable=False)

    order : Mapped['Order'] = relationship(back_populates="items")
    product : Mapped["Product"] = relationship(back_populates="order_items")

    __table_args__ = (
        CheckConstraint("quantity > 0",name="check_quantity_greater_zero"),
        CheckConstraint("price > 0",name="check_price_equal_zero"),
    )