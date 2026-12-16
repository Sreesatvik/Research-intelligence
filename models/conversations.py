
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
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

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
        server_default=text("'conversation'"),
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        server_default=text("'New Conversation'"),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'active'"),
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

    archived_at: Mapped[datetime | None] = mapped_column(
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
            name="fk_conversations_research_object",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_conversations_id_owner",
        ),
        CheckConstraint(
            "object_type_code = 'conversation'",
            name="ck_conversations_object_type",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_conversations_title",
        ),
        CheckConstraint(
            "status IN ('active', 'archived')",
            name="ck_conversations_status",
        ),
        CheckConstraint(
            "(status = 'archived' AND archived_at IS NOT NULL) "
            "OR (status = 'active' AND archived_at IS NULL)",
            name="ck_conversations_archive_state",
        ),
        Index(
            "ix_conversations_owner_updated",
            "owner_id",
            "updated_at",
        ),
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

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

    sequence_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'complete'"),
    )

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

    __table_args__ = (
        ForeignKeyConstraint(
            ["conversation_id", "owner_id"],
            ["conversations.id", "conversations.owner_id"],
            name="fk_conversation_messages_conversation_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_conversation_messages_id_owner",
        ),
        UniqueConstraint(
            "conversation_id",
            "owner_id",
            "sequence_number",
            name="uq_conversation_messages_sequence",
        ),
        CheckConstraint(
            "sequence_number > 0",
            name="ck_conversation_messages_sequence",
        ),
        CheckConstraint(
            "role IN ('system', 'user', 'assistant', 'tool')",
            name="ck_conversation_messages_role",
        ),
        CheckConstraint(
            "status IN ('pending', 'complete', 'failed')",
            name="ck_conversation_messages_status",
        ),
        CheckConstraint(
            "length(trim(content)) > 0",
            name="ck_conversation_messages_content",
        ),
        Index(
            "ix_conversation_messages_owner_created",
            "owner_id",
            "conversation_id",
            "created_at",
        ),
    )


class ConversationProject(Base):
    __tablename__ = "conversation_projects"

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["conversation_id", "owner_id"],
            ["conversations.id", "conversations.owner_id"],
            name="fk_conversation_projects_conversation",
        ),
        ForeignKeyConstraint(
            ["project_id", "owner_id"],
            ["research_projects.id", "research_projects.owner_id"],
            name="fk_conversation_projects_project",
        ),
        Index(
            "ix_conversation_projects_project",
            "owner_id",
            "project_id",
        ),
    )


class ConversationDomain(Base):
    __tablename__ = "conversation_domains"

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    domain_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["conversation_id", "owner_id"],
            ["conversations.id", "conversations.owner_id"],
            name="fk_conversation_domains_conversation",
        ),
        ForeignKeyConstraint(
            ["domain_id", "owner_id"],
            ["research_domains.id", "research_domains.owner_id"],
            name="fk_conversation_domains_domain",
        ),
        Index(
            "ix_conversation_domains_domain",
            "owner_id",
            "domain_id",
        ),
    )
