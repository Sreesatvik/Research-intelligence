
import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class DocumentSection(Base):
    __tablename__ = "document_sections"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )

    parent_section_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str | None] = mapped_column(Text)
    section_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'section'"),
    )
    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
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
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["document_id", "owner_id"],
            ["research_documents.id", "research_documents.owner_id"],
            name="fk_document_sections_document_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            "document_id",
            name="uq_document_sections_id_owner_document",
        ),
        ForeignKeyConstraint(
            ["parent_section_id", "owner_id", "document_id"],
            [
                "document_sections.id",
                "document_sections.owner_id",
                "document_sections.document_id",
            ],
            name="fk_document_sections_parent_same_document",
        ),
        CheckConstraint(
            "parent_section_id IS NULL OR parent_section_id <> id",
            name="ck_document_sections_no_self_parent",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_document_sections_title",
        ),
        CheckConstraint(
            "section_type IN ('chapter', 'section', 'subsection', 'appendix', 'other')",
            name="ck_document_sections_type",
        ),
        CheckConstraint(
            "position >= 0",
            name="ck_document_sections_position",
        ),
        Index(
            "ix_document_sections_document_order",
            "owner_id",
            "document_id",
            "parent_section_id",
            "position",
        ),
        Index(
            "ix_document_sections_parent",
            "parent_section_id",
        ),
    )
