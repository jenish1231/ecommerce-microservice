import asyncio

from fastapi import APIRouter
from google.protobuf.json_format import MessageToDict
from grpc.aio import AioRpcError

from ecommerce.brand.v1.brand_pb2 import GetBrandListRequest
from ecommerce.users.v1 import GetUserDetailRequest, GetUserListRequest
from dependencies import BrandStub, UserStub
from grpc_clients import grpc_error_to_http

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
async def list_users(stub: UserStub):
    try:
        response = await stub.GetUserList(GetUserListRequest())
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)


@router.get("/{user_id}")
async def get_user(user_id: str, stub: UserStub):
    try:
        response = await stub.GetUserDetail(GetUserDetailRequest(user_id=user_id))
        return MessageToDict(response)
    except AioRpcError as e:
        raise grpc_error_to_http(e)


@router.get("/{user_id}/products")
async def get_user_products(user_id: str, user_stub: UserStub, brand_stub: BrandStub):
    try:
        user_detail, brands_response = await asyncio.gather(
            user_stub.GetUserDetail(GetUserDetailRequest(user_id=user_id)),
            brand_stub.GetBrandList(GetBrandListRequest()),
        )
        return {
            "user": MessageToDict(user_detail),
            "products": MessageToDict(brands_response).get("brands", []),
        }
    except AioRpcError as e:
        raise grpc_error_to_http(e)
