from app.database import Base, engine
from app.models.user import User
from app.models.store import Store

Base.metadata.create_all(engine)