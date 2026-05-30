import grpc
from ecommerce.users.v1 import (
    GetUserDetailResponse,
    GetUserListRequest,
    GetUserListResponse,
    User,
    UserServiceServicer,
)
from grpc.aio import ServicerContext
from sqlalchemy import select

from src.core.users.models import User as UserModel
from src.db import AsyncSessionLocal


class UserService(UserServiceServicer):
    async def GetUserDetail(
        self, request, context: ServicerContext
    ) -> GetUserDetailResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(UserModel).where(UserModel.id == request.user_id)
            )
            user = result.scalar_one_or_none()

        if user is None:
            await context.abort(grpc.StatusCode.NOT_FOUND, "Brand not found")

        return GetUserDetailResponse(
            id=str(user.id),
            email=user.email,
            phone=user.phone,
            first_name=user.first_name,
            last_name=user.last_name,
            status=user.status,
            email_verified=user.email_verified,
            phone_verified=user.phone_verified,
            avatar_url=user.avatar_url,
            timezone=user.timezone,
            created_at=str(user.created_at),
            updated_at=str(user.updated_at),
        )

    async def GetUserList(
        self, request: GetUserListRequest, context: ServicerContext
    ) -> GetUserListResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(UserModel))
            users = result.scalars().all()

        users = [User(id=str(user.id)) for user in users]

        return GetUserListResponse(users=users)
