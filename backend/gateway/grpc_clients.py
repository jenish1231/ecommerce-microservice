import grpc
from fastapi import HTTPException
from grpc.aio import AioRpcError

from ecommerce.brand.v1.brand_pb2_grpc import BrandServiceStub
from ecommerce.products.v1 import ProductServiceStub
from ecommerce.users.v1 import UserServiceStub
from ecommerce.checkout.v1 import CheckoutServiceStub


_channels: dict[str, grpc.aio.Channel] = {}
_stubs: dict = {}

_GRPC_TO_HTTP: dict[grpc.StatusCode, int] = {
    grpc.StatusCode.NOT_FOUND: 404,
    grpc.StatusCode.ALREADY_EXISTS: 409,
    grpc.StatusCode.INVALID_ARGUMENT: 400,
    grpc.StatusCode.UNAUTHENTICATED: 401,
    grpc.StatusCode.PERMISSION_DENIED: 403,
    grpc.StatusCode.UNAVAILABLE: 503,
    grpc.StatusCode.INTERNAL: 500,
    grpc.StatusCode.FAILED_PRECONDITION: 422,
}


async def open_channels(service_addresses: dict[str, list]) -> None:
    product_address = service_addresses.get("product-service", [])[0]
    user_address = service_addresses.get("user-service", [])[0]
    checkout_address = service_addresses.get("checkout-service", [])[0]

    _channels["product"] = grpc.aio.insecure_channel(
        f"{product_address['host']}:{product_address['port']}"
    )
    _channels["user"] = grpc.aio.insecure_channel(
        f"{user_address['host']}:{user_address['port']}"
    )
    _channels["checkout"] = grpc.aio.insecure_channel(
        f"{checkout_address['host']}:{checkout_address['port']}"
    )

    # Initialize stubs after channels are created
    _stubs["brand"] = BrandServiceStub(_channels["product"])
    _stubs["product"] = ProductServiceStub(_channels["product"])
    _stubs["user"] = UserServiceStub(_channels["user"])
    _stubs["checkout"] = CheckoutServiceStub(_channels["checkout"])


async def close_channels() -> None:
    for channel in _channels.values():
        await channel.close()
    _channels.clear()
    _stubs.clear()


def get_brand_stub() -> BrandServiceStub:
    return _stubs["brand"]


def get_user_stub() -> UserServiceStub:
    return _stubs["user"]


def get_product_stub() -> ProductServiceStub:
    return _stubs["product"]


def get_checkout_stub() -> CheckoutServiceStub:
    return _stubs["checkout"]


def grpc_error_to_http(exc: AioRpcError) -> HTTPException:
    status = _GRPC_TO_HTTP.get(exc.code(), 500)
    return HTTPException(status_code=status, detail=exc.details())
