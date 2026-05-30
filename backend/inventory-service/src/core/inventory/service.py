from uuid import UUID

from ecommerce.inventory.v1 import (
    InventoryServiceServicer,
    ReserveInventoryRequest,
    ReserveInventoryResponse,
    ReleaseInventoryRequest,
    ReleaseInventoryResponse,
)
from grpc.aio import ServicerContext
from sqlalchemy import select
import grpc

from src.core.inventory.model import Inventory
from src.db import AsyncSessionLocal


class InventoryService(InventoryServiceServicer):
    async def ReserveInventory(
        self, request: ReserveInventoryRequest, context: ServicerContext
    ) -> ReserveInventoryResponse:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                for item in request.items:
                    result = await session.execute(
                        select(Inventory)
                        .where(Inventory.product_id == UUID(item.product_id))
                        .with_for_update()
                    )
                    inventory = result.scalar_one_or_none()

                    if inventory is None:
                        await session.rollback()
                        return ReserveInventoryResponse(
                            success=False,
                            message=f"Product {item.product_id} not found in inventory",
                        )

                    if inventory.quantity_available < item.quantity:
                        await session.rollback()
                        return ReserveInventoryResponse(
                            success=False,
                            message=(
                                f"Insufficient inventory for product {item.product_id}: "
                                f"requested {item.quantity}, available {inventory.quantity_available}"
                            ),
                        )

                    inventory.quantity_available -= item.quantity
                    inventory.quantity_reserved += item.quantity

        return ReserveInventoryResponse(
            success=True,
            message="Inventory reserved successfully",
        )

    async def ReleaseInventory(
        self, request: ReleaseInventoryRequest, context: ServicerContext
    ) -> ReleaseInventoryResponse:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                for item in request.items:
                    result = await session.execute(
                        select(Inventory)
                        .where(Inventory.product_id == UUID(item.product_id))
                        .with_for_update()
                    )
                    inventory = result.scalar_one_or_none()

                    if inventory is not None:
                        inventory.quantity_available += item.quantity
                        inventory.quantity_reserved = max(
                            0, inventory.quantity_reserved - item.quantity
                        )

        return ReleaseInventoryResponse(success=True)
