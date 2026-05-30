import json
import os
import time
from ecommerce.brand.v1 import Brand
from ecommerce.products.v1 import (
    CreateProductRequest,
    CreateProductResponse,
    DeleteProductRequest,
    DeleteProductResponse,
    GetProductDetailRequest,
    GetProductDetailResponse,
    GetProductListRequest,
    GetProductListResponse,
    ProductServiceServicer,
    UpdateProductRequest,
    UpdateProductResponse,
)
from grpc.aio import ServicerContext
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.core.products.model import (
    Product as ProductModel,
    Brand as BrandModel,
    ProductStatus,
)
from src.db import AsyncSessionLocal

from mercator import ProtoMapping, ProtoKey

from confluent_kafka import Producer

KAFKA_BOOTSTRAP_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
config = {"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS}
p = Producer(config)


class BrandMapping(ProtoMapping):
    __proto__ = Brand
    __source_input_type__ = BrandModel

    id = ProtoKey("id", str)
    name = ProtoKey("name")


class ProductMapping(ProtoMapping):
    __proto__ = GetProductDetailResponse
    __source_input_type__ = ProductModel

    id = ProtoKey("id", str)
    name = ProtoKey("name")
    description = ProtoKey("description")
    sku_prefix = ProtoKey("sku_prefix")
    short_desc = ProtoKey("short_desc")
    category_id = ProtoKey("category_id", str)
    tags = ProtoKey("tags", list)
    brand = ProtoKey("brand", BrandMapping)
    attributes = ProtoKey("attributes", dict)


class ProductService(ProductServiceServicer):
    async def GetProductDetail(
        self, request: GetProductDetailRequest, context: ServicerContext
    ) -> GetProductDetailResponse:
        return super().GetProductDetail(request, context)

    async def GetProductList(
        self, request: GetProductListRequest, context: ServicerContext
    ) -> GetProductListResponse:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(ProductModel).options(joinedload(ProductModel.brand))
            )
            products = result.scalars().all()

        products = [ProductMapping(product).to_protobuf() for product in products]
        return GetProductListResponse(products=products, total_count=len(products))

    async def CreateProduct(
        self, request: CreateProductRequest, context: ServicerContext
    ) -> CreateProductResponse:
        product_model = ProductModel(
            name=request.name,
            description=request.description,
            sku_prefix=request.sku_prefix,
            slug="{}-{}".format(
                request.name.lower().replace(" ", "-"), int(time.time())
            ),
            status=ProductStatus.active.value,
            short_desc=request.short_desc,
            category_id=request.category_id,
            brand_id=request.brand_id,
            tags=list(request.tags),
            attributes=dict(request.attributes),
        )
        async with AsyncSessionLocal() as session:
            session.add(product_model)
            await session.commit()
            await session.refresh(product_model)

        key = str(product_model.id)
        value = json.dumps(
            {
                "id": str(product_model.id),
                "name": product_model.name,
                "description": product_model.description,
                "sku_prefix": product_model.sku_prefix,
                "short_desc": product_model.short_desc,
                "category_id": str(product_model.category_id),
                "brand_id": str(product_model.brand_id),
                "status": product_model.status,
                "tags": product_model.tags,
                "attributes": product_model.attributes,
            }
        )  # Convert dict to JSON string

        def delivery_report(err, msg):
            if err:
                print(f"Error: {err}")
            else:
                print(
                    f"Sent to {msg.topic()} Partition {msg.partition()} Key {msg.key().decode('utf-8')}"
                )

        # 2. Produce with the key
        p.produce("product_activity", key=key, value=value, callback=delivery_report)

        return CreateProductResponse(id=str(product_model.id))

    async def UpdateProduct(
        self, request: UpdateProductRequest, context: ServicerContext
    ) -> UpdateProductResponse:
        return super().UpdateProduct(request, context)

    async def DeleteProduct(
        self, request: DeleteProductRequest, context: ServicerContext
    ) -> DeleteProductResponse:
        return super().DeleteProduct(request, context)
