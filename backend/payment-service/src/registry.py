from ecommerce.payment.v1 import add_PaymentServiceServicer_to_server
import grpc

from src.core.payment.service import PaymentService


def register_services(server: grpc.aio.Server):
    add_PaymentServiceServicer_to_server(PaymentService(), server)
