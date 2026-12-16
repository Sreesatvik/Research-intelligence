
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


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'evidence'")
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    evidence_type: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'finding'")
    )
    source_reference: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None] = mapped_column()
    metadata_json: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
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
            name="fk_evidence_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_evidence_id_owner"),
        CheckConstraint(
            "object_type_code = 'evidence'",
            name="ck_evidence_object_type",
        ),
        CheckConstraint(
            "evidence_type IN ('finding', 'observation', 'statistic', 'quotation', 'result', 'other')",
            name="ck_evidence_type",
        ),
        CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_evidence_confidence",
        ),
        Index("ix_evidence_owner_created", "owner_id", text("created_at DESC")),
    )


class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'claim'")
    )

    statement: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'proposed'")
    )
    confidence: Mapped[float | None] = mapped_column()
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
            name="fk_claims_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_claims_id_owner"),
        CheckConstraint(
            "object_type_code = 'claim'",
            name="ck_claims_object_type",
        ),
        CheckConstraint(
            "length(trim(statement)) > 0",
            name="ck_claims_statement",
        ),
        CheckConstraint(
            "status IN ('proposed', 'supported', 'contested', 'rejected', 'archived')",
            name="ck_claims_status",
        ),
        CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_claims_confidence",
        ),
        Index("ix_claims_owner_status", "owner_id", "status"),
    )


class ResearchQuestion(Base):
    __tablename__ = "research_questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'research_question'")
    )

    question: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'open'")
    )
    priority: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("3")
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
            name="fk_research_questions_research_object",
        ),
        UniqueConstraint(
            "id", "owner_id", name="uq_research_questions_id_owner"
        ),
        CheckConstraint(
            "object_type_code = 'research_question'",
            name="ck_research_questions_object_type",
        ),
        CheckConstraint(
            "length(trim(question)) > 0",
            name="ck_research_questions_text",
        ),
        CheckConstraint(
            "status IN ('open', 'active', 'answered', 'deferred', 'closed')",
            name="ck_research_questions_status",
        ),
        CheckConstraint(
            "priority BETWEEN 1 AND 5",
            name="ck_research_questions_priority",
        ),
        Index("ix_research_questions_owner_status", "owner_id", "status"),
    )


class ResearchGap(Base):
    __tablename__ = "research_gaps"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'research_gap'")
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    gap_type: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'unknown'")
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'identified'")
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
            name="fk_research_gaps_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_research_gaps_id_owner"),
        CheckConstraint(
            "object_type_code = 'research_gap'",
            name="ck_research_gaps_object_type",
        ),
        CheckConstraint(
            "gap_type IN ('theoretical', 'methodological', 'empirical', 'contextual', 'practical', 'unknown')",
            name="ck_research_gaps_type",
        ),
        CheckConstraint(
            "status IN ('identified', 'investigating', 'addressed', 'deferred')",
            name="ck_research_gaps_status",
        ),
        Index("ix_research_gaps_owner_status", "owner_id", "status"),
    )


class Annotation(Base):
    __tablename__ = "annotations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    target_object_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )

    annotation_type: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'note'")
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["target_object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_annotations_target_owner",
        ),
        UniqueConstraint("id", "owner_id", name="uq_annotations_id_owner"),
        CheckConstraint(
            "annotation_type IN ('note', 'highlight', 'question', 'critique', 'summary')",
            name="ck_annotations_type",
        ),
        CheckConstraint(
            "length(trim(content)) > 0",
            name="ck_annotations_content",
        ),
        Index(
            "ix_annotations_target_created",
            "target_object_id",
            text("created_at DESC"),
        ),
    )
