"""seed initial catalog and test organization

Revision ID: 827886193fe9
Revises: 6b00a25c49d0
Create Date: 2026-12-08 16:25:31.806871

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "827886193fe9"
down_revision: Union[str, Sequence[str], None] = "6b00a25c49d0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
