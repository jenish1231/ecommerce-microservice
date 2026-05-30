from decimal import Decimal
from uuid import UUID

from ecommerce.order.v1 import (
    CreateOrderRequest,
    CreateOrderResponse,
    GetOrderRequest,
    GetOrderResponse,
    OrderServiceServicer,
    OrderItem as ProtoOrderItem,
)
from grpc.aio import ServicerContext
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import grpc

from src.core.order.model import Order, OrderItem
from src.db import AsyncSessionLocal


class OrderService(OrderServiceServicer):
    async def CreateOrder(
        self, request: CreateOrderRequest, context: ServicerContext
    ) -> CreateOrderResponse:
        total_amount = sum(
            item.unit_price * item.quantity for item in request.items
        )

        order = Order(
            user_id=UUID(request.user_id),
            status="PENDING",
            total_amount=Decimal(str(round(total_amount, 2))),
        )

        async with AsyncSessionLocal() as session:
            session.add(order)
            await session.flush()  # get order.id before adding items

            for item in request.items:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=UUID(item.product_id),
                    quantity=item.quantity,
                    unit_price=Decimal(str(item.unit_price)),
                )
                session.add(order_item)

            await session.commit()
            await session.refresh(order)

        return CreateOrderResponse(order_id=str(order.id))

    async def GetOrder(
        self, request: GetOrderRequest, context: ServicerContext
    ) -> GetOrderResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Order)
                .options(selectinload(Order.items))
                .where(Order.id == UUID(request.order_id))
            )
            order = result.scalar_one_or_none()

        if order is None:
            await context.abort(grpc.StatusCode.NOT_FOUND, f"Order {request.order_id} not found")
            return GetOrderResponse()

        proto_items = [
            ProtoOrderItem(
                product_id=str(item.product_id),
                quantity=item.quantity,
                unit_price=float(item.unit_price),
            )
            for item in order.items
        ]

        return GetOrderResponse(
            order_id=str(order.id),
            user_id=str(order.user_id),
            status=order.status,
            items=proto_items,
            created_at=order.created_at.isoformat() if order.created_at else "",
        )
