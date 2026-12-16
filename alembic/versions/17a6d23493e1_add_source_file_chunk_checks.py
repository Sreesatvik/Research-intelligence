"""add source file chunk checks

Revision ID: 17a6d23493e1
Revises: 615b1301d369
Create Date: 2026-12-14 23:53:38.745403

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '17a6d23493e1'
down_revision: Union[str, Sequence[str], None] = '615b1301d369'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_source_files_text_sha256",
        "source_files",
        "text_sha256 IS NULL OR text_sha256 ~ '^[0-9a-f]{64}$'",
    )
    op.create_check_constraint(
        "ck_source_files_chunk_count",
        "source_files",
        "chunk_count IS NULL OR chunk_count > 0",
    )
    op.create_check_constraint(
        "ck_source_files_chunk_metadata",
        "source_files",
        "(text_sha256 IS NULL AND chunks_storage_key IS NULL AND chunk_count IS NULL) "
        "OR (text_sha256 IS NOT NULL AND chunks_storage_key IS NOT NULL AND chunk_count IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint("ck_source_files_chunk_metadata", "source_files", type_="check")
    op.drop_constraint("ck_source_files_chunk_count", "source_files", type_="check")
    op.drop_constraint("ck_source_files_text_sha256", "source_files", type_="check")
