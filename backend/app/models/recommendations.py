from backend.app.db.base import Base

from sqlalchemy import Integer, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime, timezone, timedelta

class Recommendation(Base):
    __tablename__ = "recommendations"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, primary_key=True)
    data: Mapped[dict] = mapped_column(JSON, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) + timedelta(hours=24), nullable=False)