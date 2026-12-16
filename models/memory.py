
import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class ConversationMemory(Base):
    __tablename__ = "conversation_memories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    source_message_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )

    memory_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'proposed'"),
    )

    confidence: Mapped[float | None] = mapped_column(nullable=True)

    metadata_json: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["conversation_id", "owner_id"],
            ["conversations.id", "conversations.owner_id"],
            name="fk_conversation_memories_conversation",
        ),
        ForeignKeyConstraint(
            ["source_message_id", "owner_id"],
            [
                "conversation_messages.id",
                "conversation_messages.owner_id",
            ],
            name="fk_conversation_memories_source_message",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_conversation_memories_id_owner",
        ),
        CheckConstraint(
            "memory_type IN ('summary', 'fact', 'decision', 'preference', 'context', 'other')",
            name="ck_conversation_memories_type",
        ),
        CheckConstraint(
            "status IN ('proposed', 'approved', 'archived')",
            name="ck_conversation_memories_status",
        ),
        CheckConstraint(
            "length(trim(content)) > 0",
            name="ck_conversation_memories_content",
        ),
        CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_conversation_memories_confidence",
        ),
        CheckConstraint(
            "(status = 'approved' AND approved_at IS NOT NULL) "
            "OR (status <> 'approved' AND approved_at IS NULL)",
            name="ck_conversation_memories_approval",
        ),
        Index(
            "ix_conversation_memories_owner_status",
            "owner_id",
            "status",
        ),
        Index(
            "ix_conversation_memories_conversation_created",
            "owner_id",
            "conversation_id",
            "created_at",
        ),
    )


class ResearchMemory(Base):
    __tablename__ = "research_memories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    object_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        server_default=text("'research_memory'"),
    )

    memory_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    source_object_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'proposed'"),
    )

    confidence: Mapped[float | None] = mapped_column(nullable=True)

    metadata_json: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_research_memories_research_object",
        ),
        ForeignKeyConstraint(
            ["source_object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_research_memories_source_object",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_research_memories_id_owner",
        ),
        CheckConstraint(
            "object_type_code = 'research_memory'",
            name="ck_research_memories_object_type",
        ),
        CheckConstraint(
            "memory_type IN ('finding', 'methodology', 'decision', 'insight', 'context', 'other')",
            name="ck_research_memories_type",
        ),
        CheckConstraint(
            "status IN ('proposed', 'approved', 'archived')",
            name="ck_research_memories_status",
        ),
        CheckConstraint(
            "length(trim(title)) > 0 AND length(trim(content)) > 0",
            name="ck_research_memories_content",
        ),
        CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_research_memories_confidence",
        ),
        CheckConstraint(
            "(status = 'approved' AND approved_at IS NOT NULL) "
            "OR (status <> 'approved' AND approved_at IS NULL)",
            name="ck_research_memories_approval",
        ),
        Index(
            "ix_research_memories_owner_status",
            "owner_id",
            "status",
        ),
        Index(
            "ix_research_memories_owner_type",
            "owner_id",
            "memory_type",
        ),
    )


class ResearcherPreference(Base):
    __tablename__ = "researcher_preferences"

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    preference_key: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    preference_value: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["owner_id"],
            ["users.id"],
            name="fk_researcher_preferences_owner",
        ),
        CheckConstraint(
            "length(trim(preference_key)) > 0",
            name="ck_researcher_preferences_key",
        ),
        Index(
            "ix_researcher_preferences_updated",
            "owner_id",
            "updated_at",
        ),
    )
