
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


class Investigation(Base):
    __tablename__ = "investigations"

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
        server_default=text("'investigation'"),
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'planned'"),
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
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

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_investigations_research_object",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_investigations_id_owner",
        ),
        CheckConstraint(
            "object_type_code = 'investigation'",
            name="ck_investigations_object_type",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_investigations_title",
        ),
        CheckConstraint(
            "status IN ('planned', 'active', 'paused', 'completed', 'cancelled')",
            name="ck_investigations_status",
        ),
        CheckConstraint(
            "completed_at IS NULL OR "
            "(started_at IS NOT NULL AND completed_at >= started_at)",
            name="ck_investigations_dates",
        ),
        Index(
            "ix_investigations_owner_status",
            "owner_id",
            "status",
        ),
        Index(
            "ix_investigations_owner_updated",
            "owner_id",
            "updated_at",
        ),
    )


class ResearchReport(Base):
    __tablename__ = "research_reports"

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
        server_default=text("'research_report'"),
    )

    investigation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)

    report_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'general'"),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'draft'"),
    )

    current_version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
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

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_research_reports_research_object",
        ),
        ForeignKeyConstraint(
            ["investigation_id", "owner_id"],
            ["investigations.id", "investigations.owner_id"],
            name="fk_research_reports_investigation",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_research_reports_id_owner",
        ),
        CheckConstraint(
            "object_type_code = 'research_report'",
            name="ck_research_reports_object_type",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_research_reports_title",
        ),
        CheckConstraint(
            "report_type IN ('general', 'literature_review', 'systematic_review', "
            "'progress', 'technical', 'final', 'other')",
            name="ck_research_reports_type",
        ),
        CheckConstraint(
            "status IN ('draft', 'review', 'approved', 'archived')",
            name="ck_research_reports_status",
        ),
        CheckConstraint(
            "current_version_number > 0",
            name="ck_research_reports_version",
        ),
        Index(
            "ix_research_reports_investigation",
            "owner_id",
            "investigation_id",
            "updated_at",
        ),
    )


class ResearchReportVersion(Base):
    __tablename__ = "research_report_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    report_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    snapshot: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    change_summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_by: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["report_id", "owner_id"],
            ["research_reports.id", "research_reports.owner_id"],
            name="fk_research_report_versions_report",
        ),
        ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            name="fk_research_report_versions_creator",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_research_report_versions_id_owner",
        ),
        UniqueConstraint(
            "report_id",
            "owner_id",
            "version_number",
            name="uq_research_report_versions_number",
        ),
        CheckConstraint(
            "version_number > 0",
            name="ck_research_report_versions_number",
        ),
        CheckConstraint(
            "length(trim(content)) > 0",
            name="ck_research_report_versions_content",
        ),
        Index(
            "ix_research_report_versions_history",
            "owner_id",
            "report_id",
            "version_number",
        ),
    )


class ExternalScholarlyRecord(Base):
    __tablename__ = "external_scholarly_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    external_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    abstract: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    doi: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    publication_year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    authors: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'[]'::jsonb"),
    )

    metadata_json: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    external_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["owner_id"],
            ["users.id"],
            name="fk_external_scholarly_records_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_external_scholarly_records_id_owner",
        ),
        UniqueConstraint(
            "owner_id",
            "provider",
            "external_id",
            name="uq_external_scholarly_records_provider_id",
        ),
        CheckConstraint(
            "length(trim(provider)) > 0",
            name="ck_external_scholarly_records_provider",
        ),
        CheckConstraint(
            "length(trim(external_id)) > 0",
            name="ck_external_scholarly_records_external_id",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_external_scholarly_records_title",
        ),
        CheckConstraint(
            "publication_year IS NULL OR publication_year BETWEEN 1000 AND 3000",
            name="ck_external_scholarly_records_year",
        ),
        CheckConstraint(
            "last_seen_at >= first_seen_at",
            name="ck_external_scholarly_records_seen_dates",
        ),
        Index(
            "ix_external_scholarly_records_owner_year",
            "owner_id",
            "publication_year",
        ),
        Index(
            "ix_external_scholarly_records_owner_doi",
            "owner_id",
            "doi",
        ),
    )


class ScholarlyMonitor(Base):
    __tablename__ = "scholarly_monitors"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    query_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    filters: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    frequency: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'weekly'"),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'active'"),
    )

    last_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    next_check_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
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

    __table_args__ = (
        ForeignKeyConstraint(
            ["owner_id"],
            ["users.id"],
            name="fk_scholarly_monitors_owner",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_scholarly_monitors_id_owner",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_scholarly_monitors_name",
        ),
        CheckConstraint(
            "length(trim(provider)) > 0",
            name="ck_scholarly_monitors_provider",
        ),
        CheckConstraint(
            "length(trim(query_text)) > 0",
            name="ck_scholarly_monitors_query",
        ),
        CheckConstraint(
            "frequency IN ('daily', 'weekly', 'monthly')",
            name="ck_scholarly_monitors_frequency",
        ),
        CheckConstraint(
            "status IN ('active', 'paused', 'disabled')",
            name="ck_scholarly_monitors_status",
        ),
        CheckConstraint(
            "next_check_at IS NULL OR last_checked_at IS NULL "
            "OR next_check_at > last_checked_at",
            name="ck_scholarly_monitors_schedule",
        ),
        Index(
            "ix_scholarly_monitors_owner_status",
            "owner_id",
            "status",
        ),
        Index(
            "ix_scholarly_monitors_next_check",
            "next_check_at",
            postgresql_where=text("status = 'active'"),
        ),
    )


class ScholarlyMonitorResult(Base):
    __tablename__ = "scholarly_monitor_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    monitor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    external_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    discovered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    review_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'unreviewed'"),
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["monitor_id", "owner_id"],
            ["scholarly_monitors.id", "scholarly_monitors.owner_id"],
            name="fk_scholarly_monitor_results_monitor",
        ),
        ForeignKeyConstraint(
            ["external_record_id", "owner_id"],
            [
                "external_scholarly_records.id",
                "external_scholarly_records.owner_id",
            ],
            name="fk_scholarly_monitor_results_record",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            name="uq_scholarly_monitor_results_id_owner",
        ),
        UniqueConstraint(
            "monitor_id",
            "external_record_id",
            name="uq_scholarly_monitor_results_record",
        ),
        CheckConstraint(
            "review_status IN ('unreviewed', 'saved', 'dismissed')",
            name="ck_scholarly_monitor_results_review_status",
        ),
        CheckConstraint(
            "(review_status = 'unreviewed' AND reviewed_at IS NULL) "
            "OR (review_status <> 'unreviewed' AND reviewed_at IS NOT NULL)",
            name="ck_scholarly_monitor_results_reviewed",
        ),
        Index(
            "ix_scholarly_monitor_results_owner_discovered",
            "owner_id",
            "discovered_at",
        ),
    )
