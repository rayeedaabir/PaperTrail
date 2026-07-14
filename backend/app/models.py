"""Database models. For v0.1.0 there is exactly one: Paper.

The schema is intentionally forward-compatible with the multi-project feature
(roadmap #4): when that lands, a `Project` table is added and Paper gains a
nullable `project_id` foreign key. Nothing here needs to be thrown away.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def _uuid() -> str:
    return uuid.uuid4().hex


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    filename: Mapped[str] = mapped_column(String(512))          # original upload name
    title: Mapped[str] = mapped_column(String(512), default="")  # best-effort title
    stored_path: Mapped[str] = mapped_column(Text)              # absolute path on disk
    num_pages: Mapped[int] = mapped_column(Integer, default=0)
    num_chunks: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(32), default="processing")  # processing|ready|error
    error: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "filename": self.filename,
            "title": self.title or self.filename,
            "num_pages": self.num_pages,
            "num_chunks": self.num_chunks,
            "status": self.status,
            "error": self.error,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
