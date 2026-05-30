from ecommerce.checkout.v1 import add_CheckoutServiceServicer_to_server
import grpc

from src.checkout.service import CheckoutService


def register_services(server: grpc.aio.Server, channels: dict[str, grpc.aio.Channel]):
    add_CheckoutServiceServicer_to_server(CheckoutService(channels), server)
