
import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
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


class RelationshipTypeCompatibility(Base):
    __tablename__ = "relationship_type_compatibility"

    source_type_code: Mapped[str] = mapped_column(
        String(60),
        ForeignKey("research_object_types.code"),
        primary_key=True,
    )
    relationship_type_code: Mapped[str] = mapped_column(
        String(60),
        ForeignKey("relationship_types.code"),
        primary_key=True,
    )
    target_type_code: Mapped[str] = mapped_column(
        String(60),
        ForeignKey("research_object_types.code"),
        primary_key=True,
    )
    is_active: Mapped[bool] = mapped_column(
        nullable=False,
        server_default=text("true"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        Index(
            "ix_rel_compat_relationship",
            "relationship_type_code",
            "is_active",
        ),
    )


class Relationship(Base):
    __tablename__ = "relationships"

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
    source_object_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    source_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )
    relationship_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )
    target_object_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    target_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )
    explanation: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    origin: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'researcher'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["source_object_id", "owner_id", "source_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
        ),
        ForeignKeyConstraint(
            ["target_object_id", "owner_id", "target_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
        ),
        ForeignKeyConstraint(
            [
                "source_type_code",
                "relationship_type_code",
                "target_type_code",
            ],
            [
                "relationship_type_compatibility.source_type_code",
                "relationship_type_compatibility.relationship_type_code",
                "relationship_type_compatibility.target_type_code",
            ],
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_relationships_id_owner",
        ),
        CheckConstraint(
            "source_object_id <> target_object_id",
            name="ck_relationships_different_endpoints",
        ),
        CheckConstraint(
            "origin IN ('researcher', 'system')",
            name="ck_relationships_origin",
        ),
        CheckConstraint(
            """
            relationship_type_code <> 'related_to'
            OR source_object_id < target_object_id
            """,
            name="ck_relationships_related_to_canonical_order",
        ),
        Index(
            "uq_relationships_active",
            "owner_id",
            "source_object_id",
            "relationship_type_code",
            "target_object_id",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "ix_relationships_source",
            "owner_id",
            "source_object_id",
            "relationship_type_code",
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "ix_relationships_target",
            "owner_id",
            "target_object_id",
            "relationship_type_code",
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )


class RelationshipVersion(Base):
    __tablename__ = "relationship_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    relationship_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSONB, nullable=False)
    changed_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["relationship_id", "owner_id"],
            ["relationships.id", "relationships.owner_id"],
        ),
        UniqueConstraint(
            "relationship_id",
            "version_number",
            name="uq_relationship_versions_number",
        ),
        CheckConstraint(
            "version_number > 0",
            name="ck_relationship_versions_positive",
        ),
        Index(
            "ix_relationship_versions_history",
            "relationship_id",
            text("version_number DESC"),
        ),
    )


class ObjectVersion(Base):
    __tablename__ = "object_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    object_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSONB, nullable=False)
    schema_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )
    changed_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    change_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
        ),
        UniqueConstraint(
            "object_id",
            "version_number",
            name="uq_object_versions_number",
        ),
        CheckConstraint(
            "version_number > 0",
            name="ck_object_versions_positive",
        ),
        CheckConstraint(
            "schema_version > 0",
            name="ck_object_versions_schema_positive",
        ),
        Index(
            "ix_object_versions_history",
            "object_id",
            text("version_number DESC"),
        ),
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"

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
    actor_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    actor_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    object_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
    )
    details: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )
    request_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
        ),
        CheckConstraint(
            "actor_type IN ('user', 'system')",
            name="ck_audit_events_actor_type",
        ),
        Index(
            "ix_audit_events_owner_time",
            "owner_id",
            text("created_at DESC"),
        ),
        Index(
            "ix_audit_events_object_time",
            "object_id",
            text("created_at DESC"),
            postgresql_where=text("object_id IS NOT NULL"),
        ),
        Index(
            "ix_audit_events_type_time",
            "owner_id",
            "event_type",
            text("created_at DESC"),
        ),
    )


class ObjectDeletionRecord(Base):
    __tablename__ = "object_deletion_records"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    object_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    deletion_number: Mapped[int] = mapped_column(Integer, nullable=False)
    deleted_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    deleted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    reason: Mapped[str | None] = mapped_column(Text)
    restored_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
    )
    restored_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    permanent_deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
        ),
        UniqueConstraint(
            "object_id",
            "deletion_number",
            name="uq_deletion_records_number",
        ),
        CheckConstraint(
            "restored_at IS NULL OR restored_at >= deleted_at",
            name="ck_deletion_records_restore_time",
        ),
        CheckConstraint(
            "permanent_deleted_at IS NULL OR restored_at IS NULL",
            name="ck_deletion_records_permanent_delete",
        ),
        Index(
            "ix_deletion_records_object",
            "object_id",
            text("deletion_number DESC"),
        ),
        Index(
            "ix_deletion_records_owner_time",
            "owner_id",
            text("deleted_at DESC"),
        ),
    )
