from datetime import datetime, timezone
from sqlalchemy import ForeignKey, UniqueConstraint, CheckConstraint
from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Cart(Base):

    __tablename__ = 'carts'

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id : Mapped[int] = mapped_column(ForeignKey('users.id'),unique=True
                                          ,nullable=False)
    created_at : Mapped[datetime] = mapped_column(default=lambda:datetime.now(timezone.utc),
                                                  nullable=False)
    cart_items : Mapped[list["CartItem"]] = relationship(back_populates="cart")

class CartItem(Base):

    __tablename__ = 'cart_items'

    id : Mapped[int] = mapped_column(primary_key=True)
    cart_id : Mapped[int] = mapped_column(ForeignKey('carts.id'),nullable=False)
    product_id : Mapped[int] = mapped_column(ForeignKey('products.id'),nullable=False)
    quantity : Mapped[int] = mapped_column(nullable=False,default=1)

    cart : Mapped["Cart"] = relationship(back_populates="cart_items")
    products : Mapped["Product"] = relationship(back_populates="cart_items")

    __table_args__ = (
        UniqueConstraint('cart_id', 'product_id',
                         name='uq_cart_item_id_product_id'),
        CheckConstraint('quantity >= 1', name='check_cart_item_quantity')
    )
