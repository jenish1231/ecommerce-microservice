from ecommerce.order.v1 import add_OrderServiceServicer_to_server
import grpc

from src.core.order.service import OrderService


def register_services(server: grpc.aio.Server):
    add_OrderServiceServicer_to_server(OrderService(), server)
