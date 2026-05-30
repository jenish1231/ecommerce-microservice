import json
from collections import defaultdict
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from grpc_clients import open_channels, close_channels
from routers import brands, users, products, orders

from kazoo.client import KazooClient

zk = KazooClient()
zk.start()

ZK_HOSTS = "127.0.0.1:2181"

service_addresses = defaultdict(list)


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
    await open_channels(service_addresses)
    yield
    await close_channels()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(brands.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(orders.router)
