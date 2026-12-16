
import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class CorpusCluster(Base):
    __tablename__ = "corpus_clusters"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        server_default=text("'corpus_cluster'"),
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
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
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_corpus_clusters_research_object",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_corpus_clusters_id_owner",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_corpus_clusters_name",
        ),
        Index(
            "ix_corpus_clusters_owner",
            "owner_id",
            "created_at",
        ),
    )


class CorpusClusterMembership(Base):
    __tablename__ = "corpus_cluster_memberships"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cluster_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    object_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["cluster_id", "owner_id"],
            ["corpus_clusters.id", "corpus_clusters.owner_id"],
            name="fk_cluster_memberships_cluster_owner",
        ),
        ForeignKeyConstraint(
            ["object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_cluster_memberships_object_owner",
        ),
        UniqueConstraint(
            "cluster_id",
            "object_id",
            name="uq_cluster_memberships_object",
        ),
        CheckConstraint(
            "cluster_id <> object_id",
            name="ck_cluster_memberships_different_objects",
        ),
        Index(
            "ix_cluster_memberships_object",
            "owner_id",
            "object_id",
        ),
    )


class ReadingProgress(Base):
    __tablename__ = "reading_progress"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_file_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    current_page: Mapped[int | None] = mapped_column(Integer)
    total_pages: Mapped[int | None] = mapped_column(Integer)
    progress_percent: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    last_read_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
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
            ["source_file_id", "owner_id"],
            ["source_files.id", "source_files.owner_id"],
            name="fk_reading_progress_source_owner",
        ),
        UniqueConstraint(
            "owner_id",
            "source_file_id",
            name="uq_reading_progress_source",
        ),
        CheckConstraint(
            "progress_percent BETWEEN 0 AND 100",
            name="ck_reading_progress_percent",
        ),
        CheckConstraint(
            "current_page IS NULL OR current_page > 0",
            name="ck_reading_progress_current_page",
        ),
        CheckConstraint(
            "total_pages IS NULL OR total_pages > 0",
            name="ck_reading_progress_total_pages",
        ),
        CheckConstraint(
            """
            current_page IS NULL
            OR total_pages IS NULL
            OR current_page <= total_pages
            """,
            name="ck_reading_progress_page_range",
        ),
        Index(
            "ix_reading_progress_owner_updated",
            "owner_id",
            "updated_at",
        ),
    )


class Notification(Base):
    __tablename__ = "notifications"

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
    notification_type: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    body: Mapped[str | None] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )
    is_read: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("false"),
    )
    read_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(notification_type)) > 0",
            name="ck_notifications_type",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_notifications_title",
        ),
        CheckConstraint(
            """
            (is_read = false AND read_at IS NULL)
            OR
            (is_read = true AND read_at IS NOT NULL)
            """,
            name="ck_notifications_read_consistency",
        ),
        CheckConstraint(
            "expires_at IS NULL OR expires_at >= created_at",
            name="ck_notifications_expiry",
        ),
        Index(
            "ix_notifications_owner_created",
            "owner_id",
            text("created_at DESC"),
        ),
        Index(
            "ix_notifications_unread",
            "owner_id",
            text("created_at DESC"),
            postgresql_where=text("is_read = false"),
        ),
    )


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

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
    category: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )
    in_app_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )
    email_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("false"),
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
        UniqueConstraint(
            "owner_id",
            "category",
            name="uq_notification_preferences_category",
        ),
        CheckConstraint(
            "length(trim(category)) > 0",
            name="ck_notification_preferences_category",
        ),
        Index(
            "ix_notification_preferences_owner",
            "owner_id",
        ),
    )


class EmbeddingArtifact(Base):
    __tablename__ = "embedding_artifacts"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_file_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    embedding_model: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    model_version: Mapped[str | None] = mapped_column(String(100))
    dimensions: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )
    chunking_config: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )
    storage_key: Mapped[str | None] = mapped_column(Text)
    checksum: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'pending'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["source_file_id", "owner_id"],
            ["source_files.id", "source_files.owner_id"],
            name="fk_embedding_artifacts_source_owner",
        ),
        CheckConstraint(
            "length(trim(embedding_model)) > 0",
            name="ck_embedding_artifacts_model",
        ),
        CheckConstraint(
            "dimensions > 0",
            name="ck_embedding_artifacts_dimensions",
        ),
        CheckConstraint(
            "chunk_count >= 0",
            name="ck_embedding_artifacts_chunk_count",
        ),
        CheckConstraint(
            "status IN ('pending', 'ready', 'failed', 'archived')",
            name="ck_embedding_artifacts_status",
        ),
        CheckConstraint(
            "status <> 'ready' OR storage_key IS NOT NULL",
            name="ck_embedding_artifacts_ready_storage",
        ),
        CheckConstraint(
            "checksum IS NULL OR length(checksum) = 64",
            name="ck_embedding_artifacts_checksum",
        ),
        CheckConstraint(
            """
            completed_at IS NULL
            OR status IN ('ready', 'failed', 'archived')
            """,
            name="ck_embedding_artifacts_completed_status",
        ),
        Index(
            "ix_embedding_artifacts_source_model",
            "owner_id",
            "source_file_id",
            "embedding_model",
        ),
        Index(
            "ix_embedding_artifacts_status",
            "owner_id",
            "status",
        ),
    )
