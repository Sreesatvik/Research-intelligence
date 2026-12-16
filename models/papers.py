
import uuid

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'paper'")
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    title_normalized: Mapped[str] = mapped_column(Text, nullable=False)
    subtitle: Mapped[str | None] = mapped_column(Text)
    abstract: Mapped[str | None] = mapped_column(Text)

    doi: Mapped[str | None] = mapped_column(String(255))
    doi_normalized: Mapped[str | None] = mapped_column(String(255))
    arxiv_id: Mapped[str | None] = mapped_column(String(100))

    publication_year: Mapped[int | None] = mapped_column(SmallInteger)
    venue: Mapped[str | None] = mapped_column(Text)
    publisher: Mapped[str | None] = mapped_column(Text)

    publication_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'unknown'")
    )
    language: Mapped[str | None] = mapped_column(String(20))

    metadata_verification_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'unverified'")
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_papers_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_papers_id_owner"),
        CheckConstraint(
            "object_type_code = 'paper'",
            name="ck_papers_object_type",
        ),
        CheckConstraint(
            "publication_year IS NULL OR publication_year BETWEEN 1400 AND 2200",
            name="ck_papers_publication_year",
        ),
        CheckConstraint(
            "publication_status IN "
            "('preprint', 'published', 'accepted', 'retracted', 'corrected', 'unknown')",
            name="ck_papers_publication_status",
        ),
        CheckConstraint(
            "metadata_verification_status IN "
            "('unverified', 'partial', 'verified', 'conflict')",
            name="ck_papers_metadata_verification",
        ),
        Index(
            "uq_papers_doi_owner",
            "owner_id",
            "doi_normalized",
            unique=True,
            postgresql_where=text("doi_normalized IS NOT NULL"),
        ),
        Index("ix_papers_title_norm", "owner_id", "title_normalized"),
        Index(
            "ix_papers_year",
            "owner_id",
            text("publication_year DESC"),
        ),
        Index(
            "ix_papers_updated",
            "owner_id",
            text("updated_at DESC"),
        ),
    )


class ResearchDocument(Base):
    __tablename__ = "research_documents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        server_default=text("'research_document'"),
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    document_kind: Mapped[str] = mapped_column(
        String(40), nullable=False, server_default=text("'note'")
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_research_documents_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_research_documents_id_owner"),
        CheckConstraint(
            "object_type_code = 'research_document'",
            name="ck_research_documents_object_type",
        ),
        CheckConstraint(
            "document_kind IN "
            "('note', 'methodology', 'lab_log', 'dataset_description', 'other')",
            name="ck_research_documents_kind",
        ),
        Index(
            "ix_research_documents_owner_updated",
            "owner_id",
            text("updated_at DESC"),
        ),
    )


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=False), primary_key=True
    )
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(Text, nullable=False)
    orcid: Mapped[str | None] = mapped_column(String(30))

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(display_name)) > 0",
            name="ck_authors_display_name",
        ),
        Index(
            "uq_authors_orcid",
            "orcid",
            unique=True,
            postgresql_where=text("orcid IS NOT NULL"),
        ),
        Index("ix_authors_normalized_name", "normalized_name"),
    )


class PaperAuthor(Base):
    __tablename__ = "paper_authors"

    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    paper_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True
    )
    author_order: Mapped[int] = mapped_column(
        SmallInteger, primary_key=True
    )
    author_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    original_author_text: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        ForeignKeyConstraint(
            ["paper_id", "owner_id"],
            ["papers.id", "papers.owner_id"],
            name="fk_paper_authors_paper_owner",
        ),
        ForeignKeyConstraint(
            ["author_id"],
            ["authors.id"],
            name="fk_paper_authors_author",
        ),
        UniqueConstraint(
            "paper_id",
            "author_id",
            name="uq_paper_authors_paper_author",
        ),
        CheckConstraint(
            "author_order > 0",
            name="ck_paper_authors_order",
        ),
        Index(
            "ix_paper_authors_author",
            "author_id",
            "paper_id",
        ),
    )


class SourceFile(Base):
    __tablename__ = "source_files"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_object_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    source_object_type: Mapped[str] = mapped_column(
        String(60), nullable=False
    )

    original_filename: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    text_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    chunks_storage_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    chunk_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(150), nullable=False)

    file_role: Mapped[str] = mapped_column(
        String(40), nullable=False, server_default=text("'primary'")
    )
    version_label: Mapped[str | None] = mapped_column(String(100))

    is_primary: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    processing_eligible: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    uploaded_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["source_object_id", "owner_id", "source_object_type"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_source_files_parent_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_source_files_id_owner"),
        UniqueConstraint(
            "id",
            "owner_id",
            "source_object_id",
            name="uq_source_files_id_owner_parent",
        ),
        UniqueConstraint(
            "id",
            "owner_id",
            "source_object_type",
            name="uq_source_files_id_owner_type",
        ),
        UniqueConstraint("storage_key", name="uq_source_files_storage_key"),
        CheckConstraint(
            "source_object_type IN ('paper', 'research_document')",
            name="ck_source_files_object_type",
        ),
        CheckConstraint(
            "file_role IN "
            "('primary', 'preprint', 'published', 'supplementary', 'text_source', 'other')",
            name="ck_source_files_role",
        ),
        CheckConstraint(
            "file_size_bytes > 0",
            name="ck_source_files_size",
        ),
        CheckConstraint(
            "sha256 ~ '^[0-9a-f]{64}$'",
            name="ck_source_files_sha256",
        ),
        CheckConstraint(
            "text_sha256 IS NULL OR text_sha256 ~ '^[0-9a-f]{64}$'",
            name="ck_source_files_text_sha256",
        ),
        CheckConstraint(
            "chunk_count IS NULL OR chunk_count > 0",
            name="ck_source_files_chunk_count",
        ),
        CheckConstraint(
            "(text_sha256 IS NULL AND chunks_storage_key IS NULL AND chunk_count IS NULL) "
            "OR (text_sha256 IS NOT NULL AND chunks_storage_key IS NOT NULL AND chunk_count IS NOT NULL)",
            name="ck_source_files_chunk_metadata",
        ),
        Index(
            "ix_source_files_owner_sha256",
            "owner_id",
            "sha256",
        ),
        Index(
            "ix_source_files_owner_text_sha256",
            "owner_id",
            "text_sha256",
            postgresql_where=text("text_sha256 IS NOT NULL"),
        ),
        Index(
            "uq_source_files_parent_role_version",
            "owner_id",
            "source_object_id",
            "file_role",
            "version_label",
            unique=True,
            postgresql_where=text("version_label IS NOT NULL"),
        ),
        Index(
            "uq_source_files_primary",
            "owner_id",
            "source_object_id",
            unique=True,
            postgresql_where=text("is_primary = true"),
        ),
        Index(
            "ix_source_files_owner_uploaded",
            "owner_id",
            text("uploaded_at DESC"),
        ),
        Index(
            "ix_source_files_parent",
            "owner_id",
            "source_object_id",
            text("uploaded_at DESC"),
        ),
    )


class PaperMetadataRecord(Base):
    __tablename__ = "paper_metadata_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    paper_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )

    source_type: Mapped[str] = mapped_column(String(30), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(60))
    external_identifier: Mapped[str | None] = mapped_column(String(255))

    raw_metadata: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    normalized_metadata: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )

    verification_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'unverified'")
    )
    is_current_accepted: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )

    retrieved_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["paper_id", "owner_id"],
            ["papers.id", "papers.owner_id"],
            name="fk_paper_metadata_paper_owner",
        ),
        UniqueConstraint(
            "id", "owner_id", name="uq_paper_metadata_id_owner"
        ),
        CheckConstraint(
            "source_type IN "
            "('pdf_extraction', 'crossref', 'openalex', 'arxiv', "
            "'semantic_scholar', 'researcher')",
            name="ck_paper_metadata_source_type",
        ),
        CheckConstraint(
            "verification_status IN "
            "('unverified', 'accepted', 'rejected', 'conflict')",
            name="ck_paper_metadata_verification",
        ),
        Index(
            "uq_paper_metadata_current_source",
            "paper_id",
            "source_type",
            unique=True,
            postgresql_where=text("is_current_accepted = true"),
        ),
        Index(
            "ix_paper_metadata_history",
            "paper_id",
            text("retrieved_at DESC"),
        ),
        Index(
            "ix_paper_metadata_provider",
            "provider",
            "external_identifier",
        ),
    )
