from datetime import datetime, timezone
from sqlalchemy import ForeignKey, Numeric, CheckConstraint
from decimal import Decimal
from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Payment(Base):
    __tablename__ = "payments"

    __table_args__ = (
        CheckConstraint("amount > 0", name="check_payment_amount"),
        CheckConstraint("status IN ('PENDING','PROCESSING','SUCCESS','FAILED')"),
    )

    id : Mapped[int] = mapped_column(primary_key=True)
    order_id : Mapped[int] = mapped_column(ForeignKey('orders.id', ondelete='CASCADE'),nullable=False)
    amount : Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    status : Mapped[str] = mapped_column(default = "PENDING", nullable=False)
    payment_method : Mapped[str] = mapped_column(nullable=True)
    gateway_payment_id : Mapped[str] = mapped_column(nullable=True)
    gateway_order_id: Mapped[str | None] = mapped_column(nullable=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(default=lambda : datetime.now(timezone.utc),
                                                 nullable=False)
    updated_at : Mapped[datetime] = mapped_column(default=lambda:datetime.now(timezone.utc))

    order : Mapped["Order"] = relationship(back_populates="payments")





