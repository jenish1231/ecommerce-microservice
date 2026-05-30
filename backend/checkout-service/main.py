import json
import asyncio
import os
import grpc

from src.registry import register_services
from kazoo.client import KazooClient

ZOOKEEPER_HOST = os.environ.get("ZOOKEEPER_HOST", "localhost:2181")
SERVICE_HOST = os.environ.get("SERVICE_HOST", "0.0.0.0")

zk = KazooClient(hosts=ZOOKEEPER_HOST)
zk.start()

SERVICE_NAME = "checkout-service"
SERVICE_ADDRESS = "0.0.0.0:50056"

# Downstream service channels (populated at startup from Zookeeper)
_downstream_channels: dict[str, grpc.aio.Channel] = {}


def get_downstream_channels() -> dict[str, grpc.aio.Channel]:
    return _downstream_channels


def _watch_service(service_name: str, key: str) -> None:
    """Watch a downstream service in Zookeeper and open a gRPC channel when it appears."""

    @zk.ChildrenWatch(f"/services/{service_name}")
    def _on_instances(instances):
        if not instances:
            return True  # keep watch

        instance = instances[0]
        data, _ = zk.get(f"/services/{service_name}/{instance}")
        info = json.loads(data.decode())
        address = f"{info['host']}:{info['port']}"

        if key not in _downstream_channels:
            _downstream_channels[key] = grpc.aio.insecure_channel(address)
            print(f"[checkout-service] Connected to {service_name} at {address}")

        return True  # keep watch


def register():
    zk.ensure_path(f"/services/{SERVICE_NAME}")

    data = json.dumps(
        {
            "host": SERVICE_HOST,
            "port": SERVICE_ADDRESS.split(":")[1],
        }
    ).encode("utf-8")

    zk.create(
        f"/services/{SERVICE_NAME}/instance-",
        value=data,
        ephemeral=True,
        sequence=True,
    )


async def wait_for_channels(timeout: float = 30.0) -> None:
    """Block until all downstream channels are discovered or timeout."""
    required = {"order", "inventory", "payment"}
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        if required.issubset(_downstream_channels.keys()):
            break
        if asyncio.get_event_loop().time() > deadline:
            missing = required - _downstream_channels.keys()
            raise RuntimeError(f"Timed out waiting for services: {missing}")
        await asyncio.sleep(0.5)


async def serve():
    print(f"Starting checkout-service on {SERVICE_ADDRESS}")

    # Set up watches for downstream services
    _watch_service("order-service", "order")
    _watch_service("inventory-service", "inventory")
    _watch_service("payment-service", "payment")

    # Wait for all downstream channels to be discovered
    print("[checkout-service] Waiting for downstream services...")
    await wait_for_channels(timeout=30.0)
    print("[checkout-service] All downstream services discovered.")

    server = grpc.aio.server()
    register_services(server, _downstream_channels)
    register()

    server.add_insecure_port(SERVICE_ADDRESS)
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
