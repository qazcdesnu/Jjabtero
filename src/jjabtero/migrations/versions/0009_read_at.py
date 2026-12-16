"""논문에 다 읽은 시각을 더한다.

@doc: knowledge/semantic/design/Library.md#3-스키마-변경
@doc: knowledge/semantic/design/LibraryStats.md#31-다-읽은-시각
"""

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """스키마를 이 리비전으로 올린다. 이미 다 읽은 논문은 시각을 모르므로 비워 둔다.

    @doc: knowledge/semantic/design/LibraryStats.md#31-다-읽은-시각
    """
    with op.batch_alter_table("papers") as batch:
        batch.add_column(sa.Column("read_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """스키마를 이전 리비전으로 되돌린다.

    batch 모드는 `papers`를 다시 만들며 지워, 외래 키로 PDF·주석 같은 자식 행까지 지운다.
    그래서 SQLite(3.35 이상)의 열 지우기를 그대로 쓴다.

    @doc: knowledge/semantic/design/Library.md#3-스키마-변경
    """
    op.execute("ALTER TABLE papers DROP COLUMN read_at")
