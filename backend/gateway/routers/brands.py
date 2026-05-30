from fastapi import APIRouter
from google.protobuf.json_format import MessageToDict
from grpc.aio import AioRpcError

from ecommerce.brand.v1.brand_pb2 import GetBrandDetailRequest, GetBrandListRequest
from dependencies import BrandStub
from grpc_clients import grpc_error_to_http

router = APIRouter(prefix="/brands", tags=["brands"])


@router.get("")
async def list_brands(stub: BrandStub):
    try:
        response = await stub.GetBrandList(GetBrandListRequest())
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)


@router.get("/{brand_id}")
async def get_brand(brand_id: str, stub: BrandStub):
    try:
        response = await stub.GetBrandDetail(GetBrandDetailRequest(brand_id=brand_id))
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)
