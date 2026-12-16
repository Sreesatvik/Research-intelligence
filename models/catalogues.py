
from sqlalchemy import (
     Boolean,
    CheckConstraint,
    DateTime,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class ResearchObjectType(Base):
    __tablename__ = "research_object_types"

    code: Mapped[str] = mapped_column(String(60), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=func.true()
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
    CheckConstraint(
        "code ~ '^[a-z][a-z0-9_]*$'",
        name="ck_research_object_types_code_format",
    ),
    Index("ix_research_object_types_is_active", "is_active"),
)


class RelationshipType(Base):
    __tablename__ = "relationship_types"

    code: Mapped[str] = mapped_column(String(60), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_directed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=func.true()
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=func.true()
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "code ~ '^[a-z][a-z0-9_]*$'",
            name="ck_relationship_types_code_format",
        ),
        Index("ix_relationship_types_active", "is_active"),
    )
