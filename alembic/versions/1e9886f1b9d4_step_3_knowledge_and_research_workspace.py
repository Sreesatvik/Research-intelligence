
"""step 3 knowledge and research workspace

Revision ID: 1e9886f1b9d4
Revises: d0786b086939
Create Date: 2026-12-13 16:46:19.106579

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "1e9886f1b9d4"
down_revision: Union[str, Sequence[str], None] = "d0786b086939"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "annotations",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column("target_object_id", sa.UUID(), nullable=False),
        sa.Column(
            "annotation_type",
            sa.String(length=30),
            server_default=sa.text("'note'"),
            nullable=False,
        ),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "location",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "annotation_type IN ('note', 'highlight', 'question', 'critique', 'summary')",
            name="ck_annotations_type",
        ),
        sa.CheckConstraint(
            "length(trim(content)) > 0",
            name="ck_annotations_content",
        ),
        sa.ForeignKeyConstraint(
            ["target_object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_annotations_target_owner",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_annotations_id_owner",
        ),
    )
    op.create_index(
        "ix_annotations_target_created",
        "annotations",
        ["target_object_id", sa.literal_column("created_at DESC")],
        unique=False,
    )

    op.create_table(
        "claims",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "object_type_code",
            sa.String(length=60),
            server_default=sa.text("'claim'"),
            nullable=False,
        ),
        sa.Column("statement", sa.Text(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(length=30),
            server_default=sa.text("'proposed'"),
            nullable=False,
        ),
        sa.Column("confidence", sa.Double(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "object_type_code = 'claim'",
            name="ck_claims_object_type",
        ),
        sa.CheckConstraint(
            "status IN ('proposed', 'supported', 'contested', 'rejected', 'archived')",
            name="ck_claims_status",
        ),
        sa.CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_claims_confidence",
        ),
        sa.CheckConstraint(
            "length(trim(statement)) > 0",
            name="ck_claims_statement",
        ),
        sa.ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_claims_research_object",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_claims_id_owner",
        ),
    )
    op.create_index(
        "ix_claims_owner_status",
        "claims",
        ["owner_id", "status"],
        unique=False,
    )

    op.create_table(
        "evidence",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "object_type_code",
            sa.String(length=60),
            server_default=sa.text("'evidence'"),
            nullable=False,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "evidence_type",
            sa.String(length=30),
            server_default=sa.text("'finding'"),
            nullable=False,
        ),
        sa.Column("source_reference", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Double(), nullable=True),
        sa.Column(
            "metadata_json",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "evidence_type IN ('finding', 'observation', 'statistic', 'quotation', 'result', 'other')",
            name="ck_evidence_type",
        ),
        sa.CheckConstraint(
            "object_type_code = 'evidence'",
            name="ck_evidence_object_type",
        ),
        sa.CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 0 AND 1",
            name="ck_evidence_confidence",
        ),
        sa.ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_evidence_research_object",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_evidence_id_owner",
        ),
    )
    op.create_index(
        "ix_evidence_owner_created",
        "evidence",
        ["owner_id", sa.literal_column("created_at DESC")],
        unique=False,
    )

    op.create_table(
        "research_gaps",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "object_type_code",
            sa.String(length=60),
            server_default=sa.text("'research_gap'"),
            nullable=False,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "gap_type",
            sa.String(length=30),
            server_default=sa.text("'unknown'"),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.String(length=30),
            server_default=sa.text("'identified'"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "gap_type IN ('theoretical', 'methodological', 'empirical', 'contextual', 'practical', 'unknown')",
            name="ck_research_gaps_type",
        ),
        sa.CheckConstraint(
            "object_type_code = 'research_gap'",
            name="ck_research_gaps_object_type",
        ),
        sa.CheckConstraint(
            "status IN ('identified', 'investigating', 'addressed', 'deferred')",
            name="ck_research_gaps_status",
        ),
        sa.ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_research_gaps_research_object",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_research_gaps_id_owner",
        ),
    )
    op.create_index(
        "ix_research_gaps_owner_status",
        "research_gaps",
        ["owner_id", "status"],
        unique=False,
    )

    op.create_table(
        "research_questions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "object_type_code",
            sa.String(length=60),
            server_default=sa.text("'research_question'"),
            nullable=False,
        ),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(length=30),
            server_default=sa.text("'open'"),
            nullable=False,
        ),
        sa.Column(
            "priority",
            sa.Integer(),
            server_default=sa.text("3"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "object_type_code = 'research_question'",
            name="ck_research_questions_object_type",
        ),
        sa.CheckConstraint(
            "status IN ('open', 'active', 'answered', 'deferred', 'closed')",
            name="ck_research_questions_status",
        ),
        sa.CheckConstraint(
            "length(trim(question)) > 0",
            name="ck_research_questions_text",
        ),
        sa.CheckConstraint(
            "priority BETWEEN 1 AND 5",
            name="ck_research_questions_priority",
        ),
        sa.ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_research_questions_research_object",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_research_questions_id_owner",
        ),
    )
    op.create_index(
        "ix_research_questions_owner_status",
        "research_questions",
        ["owner_id", "status"],
        unique=False,
    )

    op.create_table(
        "space_pages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "object_type_code",
            sa.String(length=60),
            server_default=sa.text("'space_page'"),
            nullable=False,
        ),
        sa.Column("parent_page_id", sa.UUID(), nullable=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "position",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "is_archived",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "object_type_code = 'space_page'",
            name="ck_space_pages_object_type",
        ),
        sa.CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_space_pages_title",
        ),
        sa.CheckConstraint(
            "parent_page_id IS NULL OR parent_page_id <> id",
            name="ck_space_pages_no_self_parent",
        ),
        sa.CheckConstraint(
            "position >= 0",
            name="ck_space_pages_position",
        ),
        sa.ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_space_pages_research_object",
        ),
        sa.ForeignKeyConstraint(
            ["parent_page_id", "owner_id", "object_type_code"],
            [
                "space_pages.id",
                "space_pages.owner_id",
                "space_pages.object_type_code",
            ],
            name="fk_space_pages_parent_same_owner",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id", "object_type_code",
            name="uq_space_pages_id_owner_type",
        ),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_space_pages_id_owner",
        ),
    )
    op.create_index(
        "ix_space_pages_owner_parent_order",
        "space_pages",
        ["owner_id", "parent_page_id", "position"],
        unique=False,
    )

    op.create_table(
        "document_sections",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column("document_id", sa.UUID(), nullable=False),
        sa.Column("parent_section_id", sa.UUID(), nullable=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column(
            "section_type",
            sa.String(length=30),
            server_default=sa.text("'section'"),
            nullable=False,
        ),
        sa.Column(
            "position",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "section_type IN ('chapter', 'section', 'subsection', 'appendix', 'other')",
            name="ck_document_sections_type",
        ),
        sa.CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_document_sections_title",
        ),
        sa.CheckConstraint(
            "parent_section_id IS NULL OR parent_section_id <> id",
            name="ck_document_sections_no_self_parent",
        ),
        sa.CheckConstraint(
            "position >= 0",
            name="ck_document_sections_position",
        ),
        sa.ForeignKeyConstraint(
            ["document_id", "owner_id"],
            ["research_documents.id", "research_documents.owner_id"],
            name="fk_document_sections_document_owner",
        ),
        sa.ForeignKeyConstraint(
            ["parent_section_id", "owner_id", "document_id"],
            [
                "document_sections.id",
                "document_sections.owner_id",
                "document_sections.document_id",
            ],
            name="fk_document_sections_parent_same_document",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id", "document_id",
            name="uq_document_sections_id_owner_document",
        ),
    )
    op.create_index(
        "ix_document_sections_document_order",
        "document_sections",
        ["owner_id", "document_id", "parent_section_id", "position"],
        unique=False,
    )
    op.create_index(
        "ix_document_sections_parent",
        "document_sections",
        ["parent_section_id"],
        unique=False,
    )

    op.create_table(
        "page_blocks",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column("page_id", sa.UUID(), nullable=False),
        sa.Column("block_type", sa.String(length=40), nullable=False),
        sa.Column(
            "position",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("referenced_object_id", sa.UUID(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "block_type IN ('text', 'heading', 'paper_reference', "
            "'evidence_reference', 'claim_reference', "
            "'research_question', 'code', 'table', 'image', 'other')",
            name="ck_page_blocks_type",
        ),
        sa.CheckConstraint(
            "(content IS NOT NULL AND length(trim(content)) > 0) "
            "OR payload <> '{}'::jsonb "
            "OR referenced_object_id IS NOT NULL",
            name="ck_page_blocks_has_content",
        ),
        sa.CheckConstraint(
            "position >= 0",
            name="ck_page_blocks_position",
        ),
        sa.ForeignKeyConstraint(
            ["page_id", "owner_id"],
            ["space_pages.id", "space_pages.owner_id"],
            name="fk_page_blocks_page_owner",
        ),
        sa.ForeignKeyConstraint(
            ["referenced_object_id", "owner_id"],
            ["research_objects.id", "research_objects.owner_id"],
            name="fk_page_blocks_referenced_object_owner",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id", "owner_id",
            name="uq_page_blocks_id_owner",
        ),
    )
    op.create_index(
        "ix_page_blocks_page_order",
        "page_blocks",
        ["owner_id", "page_id", "position"],
        unique=False,
    )
    op.create_index(
        "ix_page_blocks_referenced_object",
        "page_blocks",
        ["referenced_object_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        "ix_page_blocks_referenced_object",
        table_name="page_blocks",
    )
    op.drop_index(
        "ix_page_blocks_page_order",
        table_name="page_blocks",
    )
    op.drop_table("page_blocks")

    op.drop_index(
        "ix_document_sections_parent",
        table_name="document_sections",
    )
    op.drop_index(
        "ix_document_sections_document_order",
        table_name="document_sections",
    )
    op.drop_table("document_sections")

    op.drop_index(
        "ix_space_pages_owner_parent_order",
        table_name="space_pages",
    )
    op.drop_table("space_pages")

    op.drop_index(
        "ix_research_questions_owner_status",
        table_name="research_questions",
    )
    op.drop_table("research_questions")

    op.drop_index(
        "ix_research_gaps_owner_status",
        table_name="research_gaps",
    )
    op.drop_table("research_gaps")

    op.drop_index(
        "ix_evidence_owner_created",
        table_name="evidence",
    )
    op.drop_table("evidence")

    op.drop_index(
        "ix_claims_owner_status",
        table_name="claims",
    )
    op.drop_table("claims")

    op.drop_index(
        "ix_annotations_target_created",
        table_name="annotations",
    )
    op.drop_table("annotations")
