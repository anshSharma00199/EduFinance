"""Bring missing provenance columns in line with the ORM."""

import sqlalchemy as sa

from alembic import op

revision = "002_source_links"
down_revision = "001_initial_schema"


def upgrade() -> None:
    for table in ("tuition_records", "scholarships"):
        with op.batch_alter_table(table) as batch:
            batch.add_column(sa.Column("source_record_id", sa.Uuid(), nullable=True))
            batch.create_foreign_key(
                f"fk_{table}_source", "source_records", ["source_record_id"], ["id"]
            )


def downgrade() -> None:
    for table in ("tuition_records", "scholarships"):
        with op.batch_alter_table(table) as batch:
            batch.drop_constraint(f"fk_{table}_source", type_="foreignkey")
            batch.drop_column("source_record_id")
