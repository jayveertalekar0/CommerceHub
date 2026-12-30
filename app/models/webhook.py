from datetime import datetime, timezone
from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column

class WebhookEvents(Base):
    __tablename__ = "webhook_events"

    id : Mapped[int] = mapped_column(primary_key=True)
    event_id : Mapped[str] = mapped_column(unique=True,nullable=False)
    event_type : Mapped[str] = mapped_column(nullable=False)
    received_at : Mapped[datetime] = mapped_column(default=datetime.now(timezone.utc))
    processed : Mapped[datetime] = mapped_column(default=False)






