import json
import os

import grpc
from confluent_kafka import Producer
from grpc.aio import ServicerContext

from ecommerce.checkout.v1 import (
    CheckoutServiceServicer,
    PlaceOrderRequest,
    PlaceOrderResponse,
)
from ecommerce.order.v1 import (
    OrderServiceStub,
    CreateOrderRequest,
    OrderItem as OrderProtoItem,
)
from ecommerce.inventory.v1 import (
    InventoryServiceStub,
    ReserveInventoryRequest,
    ReleaseInventoryRequest,
    InventoryItem,
)
from ecommerce.payment.v1 import (
    PaymentServiceStub,
    ProcessPaymentRequest,
)

KAFKA_BOOTSTRAP_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = "order-events-topic"

_kafka_producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS})


def _delivery_report(err, msg):
    if err:
        print(f"[checkout-service] Kafka delivery error: {err}")
    else:
        print(
            f"[checkout-service] Kafka event delivered to "
            f"{msg.topic()}[{msg.partition()}] offset {msg.offset()}"
        )


def _publish(event: dict) -> None:
    _kafka_producer.produce(
        KAFKA_TOPIC,
        key=event.get("order_id", ""),
        value=json.dumps(event),
        callback=_delivery_report,
    )
    _kafka_producer.poll(0)  # trigger delivery callbacks


class CheckoutService(CheckoutServiceServicer):
    def __init__(self, channels: dict[str, grpc.aio.Channel]):
        self._order_stub = OrderServiceStub(channels["order"])
        self._inventory_stub = InventoryServiceStub(channels["inventory"])
        self._payment_stub = PaymentServiceStub(channels["payment"])

    async def PlaceOrder(
        self, request: PlaceOrderRequest, context: ServicerContext
    ) -> PlaceOrderResponse:
        # ── Step 1: Create order ──────────────────────────────────────────────
        create_order_response = await self._order_stub.CreateOrder(
            CreateOrderRequest(
                user_id=request.user_id,
                items=[
                    OrderProtoItem(
                        product_id=item.product_id,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                    )
                    for item in request.items
                ],
            )
        )
        order_id = create_order_response.order_id
        print(f"[checkout-service] Order created: {order_id}")

        # ── Step 2: Reserve inventory ─────────────────────────────────────────
        reserve_response = await self._inventory_stub.ReserveInventory(
            ReserveInventoryRequest(
                order_id=order_id,
                items=[
                    InventoryItem(
                        product_id=item.product_id,
                        quantity=item.quantity,
                    )
                    for item in request.items
                ],
            )
        )

        if not reserve_response.success:
            await context.abort(
                grpc.StatusCode.FAILED_PRECONDITION,
                f"Inventory reservation failed: {reserve_response.message}",
            )
            return PlaceOrderResponse()

        print(f"[checkout-service] Inventory reserved for order {order_id}")

        # ── Step 3: Process payment ───────────────────────────────────────────
        total_amount = sum(item.unit_price * item.quantity for item in request.items)

        payment_response = await self._payment_stub.ProcessPayment(
            ProcessPaymentRequest(
                order_id=order_id,
                user_id=request.user_id,
                amount=total_amount,
                currency="USD",
            )
        )

        if not payment_response.success:
            # Compensate: release inventory
            await self._inventory_stub.ReleaseInventory(
                ReleaseInventoryRequest(
                    order_id=order_id,
                    items=[
                        InventoryItem(
                            product_id=item.product_id,
                            quantity=item.quantity,
                        )
                        for item in request.items
                    ],
                )
            )
            await context.abort(
                grpc.StatusCode.INTERNAL,
                f"Payment failed: {payment_response.message}",
            )
            return PlaceOrderResponse()

        print(
            f"[checkout-service] Payment successful for order {order_id}, "
            f"transaction={payment_response.transaction_id}"
        )

        # ── Step 4: Publish Kafka events ──────────────────────────────────────
        _publish({
            "type": "OrderCreated",
            "order_id": order_id,
            "user_id": request.user_id,
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in request.items
            ],
        })

        _publish({
            "type": "InventoryReserved",
            "order_id": order_id,
            "items": [
                {"product_id": item.product_id, "quantity": item.quantity}
                for item in request.items
            ],
        })

        _publish({
            "type": "PaymentSuccessful",
            "order_id": order_id,
            "payment_info": {
                "amount": total_amount,
                "currency": "USD",
                "transaction_id": payment_response.transaction_id,
            },
        })

        # Flush to ensure delivery
        _kafka_producer.flush(timeout=5)

        return PlaceOrderResponse(order_id=order_id, status="CONFIRMED")
