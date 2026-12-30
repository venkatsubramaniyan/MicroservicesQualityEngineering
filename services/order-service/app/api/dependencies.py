from pathlib import Path
from typing import Annotated

import httpx
from fastapi import Depends
from sqlalchemy.orm import Session

from app.clients.inventory_client import InventoryClient
from app.clients.product_client import ProductClient
from app.config.database import get_db
from app.config.settings import settings
from app.services.order_service import OrderService


REPO_ROOT = Path(__file__).resolve().parents[4]

SERVICE_TOKEN_PATH = (
    REPO_ROOT / "secrets" / "order_service_token.txt"
)


async def get_order_service(
    session: Annotated[Session, Depends(get_db)],
):
    service_token = SERVICE_TOKEN_PATH.read_text(
        encoding="utf-8"
    ).strip()

    headers = {
        "Authorization": f"Bearer {service_token}",
    }

    async with (
        httpx.AsyncClient(
            base_url=str(settings.product_service_base_url),
            headers=headers,
            timeout=10.0,
        ) as product_http_client,
        httpx.AsyncClient(
            base_url=str(settings.inventory_service_base_url),
            headers=headers,
            timeout=10.0,
        ) as inventory_http_client,
    ):
        yield OrderService(
            session=session,
            product_client=ProductClient(product_http_client),
            inventory_client=InventoryClient(inventory_http_client),
        )