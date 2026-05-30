from ecommerce.brand.v1.brand_pb2_grpc import add_BrandServiceServicer_to_server
from ecommerce.products.v1 import add_ProductServiceServicer_to_server
import grpc

from src.core.products.service import ProductService
from src.core.brands.service import BrandService


def register_services(server: grpc.aio.Server):
    add_BrandServiceServicer_to_server(BrandService(), server)
    add_ProductServiceServicer_to_server(ProductService(), server)
