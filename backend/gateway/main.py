import asyncio
import json
import os
from collections import defaultdict
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from grpc_clients import open_channels, close_channels
from routers import brands, users, products, orders

from kazoo.client import KazooClient

ZOOKEEPER_HOST = os.environ.get("ZOOKEEPER_HOST", "localhost:2181")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")

zk = KazooClient(hosts=ZOOKEEPER_HOST)
zk.start()

service_addresses = defaultdict(list)

_REQUIRED_SERVICES = ["product-service", "user-service", "checkout-service"]


async def wait_for_services(timeout: float = 30.0) -> None:
    """Block until all required downstream services are discovered in Zookeeper."""
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        if all(len(service_addresses.get(s, [])) > 0 for s in _REQUIRED_SERVICES):
            return
        if asyncio.get_event_loop().time() > deadline:
            missing = [s for s in _REQUIRED_SERVICES if not service_addresses.get(s)]
            raise RuntimeError(f"Timed out waiting for services: {missing}")
        await asyncio.sleep(0.5)


def watch_instance_changes(service_name):
    """Watcher for a specific service's instances (e.g., /services/product-service)"""

    @zk.ChildrenWatch(f"/services/{service_name}")
    def instance_manager(instances):
        print(f"Update for {service_name}: {len(instances)} instances active.")
        for inst in instances:
            data, stat = zk.get(f"/services/{service_name}/{inst}")  # type: ignore
            try:
                info = json.loads(data.decode())
                print(f"  -> Instance {inst} at {info['host']}:{info['port']}")

                service_addresses[service_name].append(
                    info
                )  # For simplicity, we take the first instance
            except json.JSONDecodeError as e:
                print(e)
                print(f"Invalid data for instance {inst} of {service_name}")

        # Here you would update your gRPC Load Balancer or connection pool
        return True  # Keep the watch alive


@zk.ChildrenWatch("/services/")
def sync_services(children):
    for service in children:
        watch_instance_changes(service)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await wait_for_services()
    await open_channels(service_addresses)
    yield
    await close_channels()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(brands.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(orders.router)
