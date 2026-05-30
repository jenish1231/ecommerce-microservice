from typing import List
from pydantic import BaseModel

from ecommerce.checkout.v1 import (
    CheckoutServiceStub,
    PlaceOrderRequest,
    OrderItem as CheckoutOrderItem,
)
from fastapi import APIRouter
from google.protobuf.json_format import MessageToDict
from grpc.aio import AioRpcError

from dependencies import CheckoutStub
from grpc_clients import grpc_error_to_http

router = APIRouter(prefix="/api/orders", tags=["orders"])


class OrderItemBody(BaseModel):
    product_id: str
    quantity: int
    unit_price: float


class OrderRequestBody(BaseModel):
    user_id: str
    items: List[OrderItemBody]


@router.post("")
async def place_order(body: OrderRequestBody, stub: CheckoutStub):
    try:
        response = await stub.PlaceOrder(
            PlaceOrderRequest(
                user_id=body.user_id,
                items=[
                    CheckoutOrderItem(
                        product_id=item.product_id,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                    )
                    for item in body.items
                ],
            )
        )
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)
