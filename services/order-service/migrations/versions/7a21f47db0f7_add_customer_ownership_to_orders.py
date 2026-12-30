"""add customer ownership to orders"""

from alembic import op
import sqlalchemy as sa


revision = "7a21f47db0f7"
down_revision = "c8d7716aaa07"
branch_labels = None
depends_on = None


def upgrade() -> None:

    op.add_column(
        "orders",
        sa.Column(
            "customer_id",
            sa.String(length=100),
            nullable=True,
        ),
    )

    op.execute(
        """
        UPDATE orders
        SET customer_id = 'customer-001'
        WHERE order_id = 'bb068502-ff66-45bd-a285-b8356fe87edf'
        """
    )

    op.alter_column(
        "orders",
        "customer_id",
        existing_type=sa.String(length=100),
        nullable=False,
    )

    op.create_index(
        "ix_orders_customer_id",
        "orders",
        ["customer_id"],
        unique=False,
    )


def downgrade() -> None:

    op.drop_index(
        "ix_orders_customer_id",
        table_name="orders",
    )

    op.drop_column("orders", "customer_id")