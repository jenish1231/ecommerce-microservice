import grpc
from grpc.aio import ServicerContext
from sqlalchemy import select

from src.db import AsyncSessionLocal
from src.core.brands.model import Brand as BrandModel

from ecommerce.brand.v1 import (
    GetBrandDetailRequest,
    GetBrandDetailResponse,
    GetBrandListResponse,
    GetBrandListRequest,
)
from ecommerce.common.v1 import Meta
from ecommerce.brand.v1 import BrandServiceServicer


def _brand_to_response(brand: BrandModel) -> GetBrandDetailResponse:
    return GetBrandDetailResponse(
        id=str(brand.id),
        name=brand.name,
        slug=brand.slug,
        logo_url=brand.logo_url or "",
        created_at=brand.created_at.isoformat() if brand.created_at else "",
    )


class BrandService(BrandServiceServicer):
    async def GetBrandDetail(
        self, request: GetBrandDetailRequest, context: ServicerContext
    ) -> GetBrandDetailResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(BrandModel).where(BrandModel.id == str(request.brand_id))
            )
            brand = result.scalar_one_or_none()

        if brand is None:
            await context.abort(grpc.StatusCode.NOT_FOUND, "Brand not found")

        return _brand_to_response(brand)

    async def GetBrandList(
        self, request: GetBrandListRequest, context: ServicerContext
    ) -> GetBrandListResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BrandModel))
            brands = result.scalars().all()

        return GetBrandListResponse(
            brands=[_brand_to_response(brand) for brand in brands],
            meta=Meta(total_count=len(brands)),
        )
