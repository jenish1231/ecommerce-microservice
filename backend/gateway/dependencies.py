from typing import Annotated

from fastapi import Depends

from ecommerce.brand.v1.brand_pb2_grpc import BrandServiceStub
from ecommerce.users.v1 import UserServiceStub
from ecommerce.products.v1 import ProductServiceStub
from grpc_clients import get_brand_stub, get_product_stub, get_user_stub

BrandStub = Annotated[BrandServiceStub, Depends(get_brand_stub)]
UserStub = Annotated[UserServiceStub, Depends(get_user_stub)]
ProductStub = Annotated[ProductServiceStub, Depends(get_product_stub)]
