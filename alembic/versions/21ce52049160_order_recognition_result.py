"""order recognition result

Revision ID: 21ce52049160
Revises: 827886193fe9
Create Date: 2026-12-08 16:27:18.837423

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "21ce52049160"
down_revision: Union[str, Sequence[str], None] = "827886193fe9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
