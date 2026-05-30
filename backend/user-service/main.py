import json
import asyncio
import grpc


from src.registry import register_services
from kazoo.client import KazooClient

ZK_HOSTS = "127.0.0.1:2181"
SERVICE_NAME = "user-service"
SERVICE_ADDRESS = "0.0.0.0:50052"

zk = KazooClient()
zk.start()


def register():
    zk.ensure_path(f"/services/{SERVICE_NAME}")

    data = json.dumps(
        {
            "host": SERVICE_ADDRESS.split(":")[0],
            "port": SERVICE_ADDRESS.split(":")[1],
        }
    ).encode("utf-8")
    # Create Ephemeral Node: ephemeral=True means it disappears if the app crashes
    zk.create(
        f"/services/{SERVICE_NAME}/instance-",
        value=data,
        ephemeral=True,
        sequence=True,
    )


async def serve():
    server = grpc.aio.server()
    register()
    register_services(server)

    server.add_insecure_port(SERVICE_ADDRESS)
    print(f"Starting server on {SERVICE_ADDRESS}")
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
