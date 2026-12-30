from sqlalchemy import Enum
from sqlalchemy import Integer, String
from sqlalchemy.orm import mapped_column, Mapped, relationship
from app.db.database import Base
from app.models.enums import UserRoles
from app.models.store import Store
from app.models.orders import Order


class User(Base):
    __tablename__ = 'users'
    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    username :Mapped[str] = mapped_column(String,unique=True,nullable=False)
    email : Mapped[str] = mapped_column(String,unique=True,nullable=False)
    password_hash : Mapped[str] = mapped_column(String,nullable=False)
    role : Mapped[UserRoles] = mapped_column(Enum(UserRoles),
                                             default=UserRoles.CUSTOMER,
                                             nullable=False)

    stores : Mapped[list["Store"]] = relationship(back_populates="owner")
    orders : Mapped[list["Order"]] = relationship(back_populates="user")