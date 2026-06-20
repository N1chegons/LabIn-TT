import datetime

from sqlalchemy import text
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    phone: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str]
    comment: Mapped[str]

    priority: Mapped[int] = mapped_column(default=3)
    summary: Mapped[str] = mapped_column(nullable=True)
    topic: Mapped[str] = mapped_column(nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(
        server_default=text(
            "TIMEZONE('utc', now())")
    )