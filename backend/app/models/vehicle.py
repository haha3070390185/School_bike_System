from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    owner_id: Mapped[str] = mapped_column(String(50), ForeignKey("users.user_id"), index=True)
    plate_number: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    vehicle_type: Mapped[str] = mapped_column(String(50))
    battery_type: Mapped[str] = mapped_column(String(50))
    is_lithium: Mapped[bool] = mapped_column(Boolean, default=False)
    photo_url: Mapped[str] = mapped_column(Text, default="")
    qr_code_url: Mapped[str] = mapped_column(Text, default="")
    qr_code_data: Mapped[str] = mapped_column(String(200), unique=True)
    status: Mapped[str] = mapped_column(String(20), default="待审核")
    reject_reason: Mapped[str] = mapped_column(Text, default="", nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
