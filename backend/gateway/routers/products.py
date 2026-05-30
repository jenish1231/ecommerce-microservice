from ecommerce.products.v1 import (
    CreateProductRequest,
    GetProductDetailRequest,
    GetProductListRequest,
)
from fastapi import APIRouter
from google.protobuf.json_format import MessageToDict
from grpc.aio import AioRpcError

from dependencies import ProductStub
from grpc_clients import grpc_error_to_http

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
async def list_products(stub: ProductStub):
    try:
        response = await stub.GetProductList(GetProductListRequest())
        print(response)
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)


@router.get("/{product_id}")
async def get_product_detail(product_id: str, stub: ProductStub):
    try:
        response = await stub.GetProductDetail(
            GetProductDetailRequest(product_id=product_id)
        )
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)


@router.post("")
async def create_product(stub: ProductStub):
    try:
        create_product_request = CreateProductRequest(
            name="New Product",
            brand_id="72201acd-fcc6-4fb4-9acd-c10ed5ef70b4",
            description="A sample product for testing",
            sku_prefix="NP-3",
            short_desc="A sample product",
            category_id="00000001-0000-0000-0000-000000000001",
            tags=["sample", "test"],
            attributes={"color": "red", "size": "M"},
        )
        response = await stub.CreateProduct(create_product_request)
        return MessageToDict(response)

    except AioRpcError as e:
        raise grpc_error_to_http(e)
