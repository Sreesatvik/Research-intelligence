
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
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class SpacePage(Base):
    __tablename__ = "space_pages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        server_default=text("'space_page'"),
    )

    parent_page_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    is_archived: Mapped[bool] = mapped_column(
        nullable=False, server_default=text("false")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_space_pages_research_object",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_space_pages_id_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            "object_type_code",
            name="uq_space_pages_id_owner_type",
        ),
        ForeignKeyConstraint(
            ["parent_page_id", "owner_id", "object_type_code"],
            [
                "space_pages.id",
                "space_pages.owner_id",
                "space_pages.object_type_code",
            ],
            name="fk_space_pages_parent_same_owner",
        ),
        CheckConstraint(
            "object_type_code = 'space_page'",
            name="ck_space_pages_object_type",
        ),
        CheckConstraint(
            "parent_page_id IS NULL OR parent_page_id <> id",
            name="ck_space_pages_no_self_parent",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_space_pages_title",
        ),
        CheckConstraint(
            "position >= 0",
            name="ck_space_pages_position",
        ),
        Index(
            "ix_space_pages_owner_parent_order",
            "owner_id",
            "parent_page_id",
            "position",
        ),
    )


class PageBlock(Base):
    __tablename__ = "page_blocks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    page_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )

    block_type: Mapped[str] = mapped_column(
        String(40), nullable=False
    )
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )

    content: Mapped[str | None] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )

    referenced_object_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["page_id", "owner_id"],
            ["space_pages.id", "space_pages.owner_id"],
            name="fk_page_blocks_page_owner",
        ),
        ForeignKeyConstraint(
            ["referenced_object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_page_blocks_referenced_object_owner",
        ),
        UniqueConstraint(
            "id", "owner_id", name="uq_page_blocks_id_owner"
        ),
        CheckConstraint(
            "block_type IN "
            "('text', 'heading', 'paper_reference', "
            "'evidence_reference', 'claim_reference', "
            "'research_question', 'code', 'table', 'image', 'other')",
            name="ck_page_blocks_type",
        ),
        CheckConstraint(
            "position >= 0",
            name="ck_page_blocks_position",
        ),
        CheckConstraint(
            "(content IS NOT NULL AND length(trim(content)) > 0) "
            "OR payload <> '{}'::jsonb "
            "OR referenced_object_id IS NOT NULL",
            name="ck_page_blocks_has_content",
        ),
        Index(
            "ix_page_blocks_page_order",
            "owner_id",
            "page_id",
            "position",
        ),
        Index(
            "ix_page_blocks_referenced_object",
            "referenced_object_id",
        ),
    )
