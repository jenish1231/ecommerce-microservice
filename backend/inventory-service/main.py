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

SERVICE_NAME = "inventory-service"
SERVICE_ADDRESS = "0.0.0.0:50054"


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


async def serve():
    print(f"Starting inventory-service on {SERVICE_ADDRESS}")
    server = grpc.aio.server()
    register_services(server)
    register()

    server.add_insecure_port(SERVICE_ADDRESS)
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
