from ecommerce.users.v1 import add_UserServiceServicer_to_server
import grpc

from src.core.users.service import UserService


def register_services(server: grpc.aio.Server):
    add_UserServiceServicer_to_server(UserService(), server)
