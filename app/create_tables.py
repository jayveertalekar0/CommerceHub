from app.database import Base, engine
from app.models.user import User
from app.models.store import Store
from app.models.product import Product
from app.models.carts import Cart, CartItem

Base.metadata.create_all(engine)