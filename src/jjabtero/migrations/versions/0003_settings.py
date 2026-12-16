"""사용자 설정 테이블을 만든다.

@doc: knowledge/semantic/design/Library.md#3-스키마-변경
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """스키마를 이 리비전으로 올린다.

    @doc: knowledge/semantic/design/Library.md#3-스키마-변경
    """
    op.create_table(
        "settings",
        sa.Column("key", sa.String(), primary_key=True),
        sa.Column("value", sa.String(), nullable=False),
    )


def downgrade() -> None:
    """스키마를 이전 리비전으로 되돌린다.

    @doc: knowledge/semantic/design/Library.md#3-스키마-변경
    """
    op.drop_table("settings")
