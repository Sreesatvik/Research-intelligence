
import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Uuid

from db.base import Base


class ResearchObject(Base):
    __tablename__ = "research_objects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    object_type_code: Mapped[str] = mapped_column(
        String(60),
        ForeignKey("research_object_types.code"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    deleted_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_research_objects_id_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            "object_type_code",
            name="uq_research_objects_id_owner_type",
        ),
        CheckConstraint(
            "deleted_by IS NULL OR deleted_at IS NOT NULL",
            name="ck_research_objects_deleted_by_requires_deleted_at",
        ),
        Index("ix_research_objects_owner_id", "owner_id"),
        Index("ix_research_objects_type_code", "object_type_code"),
    )
