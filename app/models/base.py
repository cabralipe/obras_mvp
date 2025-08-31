from __future__ import annotations

import datetime as dt
from typing import Any, Dict

from sqlalchemy import Column, DateTime, Integer

from ..extensions import db


class BaseModel(db.Model):  # type: ignore[misc]
    """Abstract base with id and timestamps."""

    __abstract__ = True

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, nullable=False, default=dt.datetime.utcnow, index=True)
    updated_at = Column(
        DateTime, nullable=False, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow, index=True
    )

    def as_dict(self) -> Dict[str, Any]:
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
