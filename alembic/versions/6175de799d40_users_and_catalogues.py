
"""Create users and central catalogues.

Revision ID: 6175de799d40
"""

from alembic import op
import sqlalchemy as sa


revision = "6175de799d40"
down_revision = None
branch_labels = None
depends_on = None


OBJECT_TYPES = [
    ("research_domain", "Research Domain"),
    ("research_project", "Research Project"),
    ("paper", "Paper"),
    ("research_document", "Research Document"),
    ("evidence", "Evidence"),
    ("annotation", "Annotation"),
    ("evidence_collection", "Evidence Collection"),
    ("claim", "Claim"),
    ("research_question", "Research Question"),
    ("research_gap", "Research Gap"),
    ("space_page", "Space Page"),
    ("conversation", "Conversation"),
    ("research_memory", "Research Memory"),
    ("investigation", "Investigation"),
    ("research_report", "Research Report"),
    ("corpus_cluster", "Corpus Cluster"),
]

RELATIONSHIP_TYPES = [
    ("cites", "Cites"),
    ("version_of", "Version Of"),
    ("related_to", "Related To"),
    ("supports", "Supports"),
    ("contradicts", "Contradicts"),
    ("extends", "Extends"),
    ("explains", "Explains"),
    ("depends_on", "Depends On"),
    ("refines", "Refines"),
    ("replaces", "Replaces"),
    ("splits_into", "Splits Into"),
    ("merges_into", "Merges Into"),
    ("derived_from", "Derived From"),
    ("parent_question_of", "Parent Question Of"),
    ("leads_to", "Leads To"),
    ("addresses", "Addresses"),
    ("annotates", "Annotates"),
    ("investigates", "Investigates"),
    ("produces", "Produces"),
    ("references", "References"),
]


def upgrade():
    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(always=False),
            primary_key=True,
        ),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=True),
        sa.Column("google_sub", sa.String(255), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "length(trim(email)) > 0",
            name="ck_users_email_not_empty",
        ),
    )

    op.create_index(
        "uq_users_email_lower",
        "users",
        [sa.text("lower(email)")],
        unique=True,
    )

    op.create_index(
        "uq_users_google_sub",
        "users",
        ["google_sub"],
        unique=True,
        postgresql_where=sa.text("google_sub IS NOT NULL"),
    )

    op.create_table(
        "research_object_types",
        sa.Column("code", sa.String(60), primary_key=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "code ~ '^[a-z][a-z0-9_]*$'",
            name="ck_research_object_types_code_format",
        ),
    )

    op.create_index(
        "ix_research_object_types_is_active",
        "research_object_types",
        ["is_active"],
    )

    op.create_table(
        "relationship_types",
        sa.Column("code", sa.String(60), primary_key=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "is_directed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "code ~ '^[a-z][a-z0-9_]*$'",
            name="ck_relationship_types_code_format",
        ),
    )

    op.create_index(
        "ix_relationship_types_active",
        "relationship_types",
        ["is_active"],
    )

    op.bulk_insert(
        sa.table(
            "research_object_types",
            sa.column("code", sa.String),
            sa.column("display_name", sa.String),
        ),
        [
            {"code": code, "display_name": name}
            for code, name in OBJECT_TYPES
        ],
    )

    op.bulk_insert(
        sa.table(
            "relationship_types",
            sa.column("code", sa.String),
            sa.column("display_name", sa.String),
        ),
        [
            {"code": code, "display_name": name}
            for code, name in RELATIONSHIP_TYPES
        ],
    )


def downgrade():
    op.drop_index("ix_relationship_types_active", table_name="relationship_types")
    op.drop_table("relationship_types")

    op.drop_index(
        "ix_research_object_types_is_active",
        table_name="research_object_types",
    )
    op.drop_table("research_object_types")

    op.drop_index("uq_users_google_sub", table_name="users")
    op.drop_index("uq_users_email_lower", table_name="users")
    op.drop_table("users")
