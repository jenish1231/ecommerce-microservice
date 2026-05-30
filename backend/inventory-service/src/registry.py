from ecommerce.inventory.v1 import add_InventoryServiceServicer_to_server
import grpc

from src.core.inventory.service import InventoryService


def register_services(server: grpc.aio.Server):
    add_InventoryServiceServicer_to_server(InventoryService(), server)
