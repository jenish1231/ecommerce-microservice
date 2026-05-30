import time
import os
from uuid import uuid4
import json
import asyncio
import grpc

from src.registry import register_services
from kazoo.client import KazooClient
from apscheduler.schedulers.background import BackgroundScheduler

ZOOKEEPER_HOST = os.environ.get("ZOOKEEPER_HOST", "localhost:2181")
SERVICE_HOST = os.environ.get("SERVICE_HOST", "0.0.0.0")

zk = KazooClient(hosts=ZOOKEEPER_HOST)
zk.start()

id = uuid4()


def my_job():
    lock = zk.Lock("/services/product-service/lock")

    try:
        if lock.acquire(blocking=False):
            print("Running scheduled job...", id)
            time.sleep(1)  # Simulate a long-running job
            print("Job completed.", id)
            lock.release()
        else:
            print("Another instance is already running the job.")

    except Exception:
        print("Failed to acquire lock, another instance is running the job.")
        if lock.is_acquired:
            lock.release()


# scheduler = BackgroundScheduler()
# scheduler.add_job(my_job, "interval", seconds=5)
# scheduler.start()

ZK_HOSTS = "127.0.0.1:2181"
SERVICE_NAME = "product-service"
SERVICE_ADDRESS = "0.0.0.0:50051"


def register():
    zk.ensure_path(f"/services/{SERVICE_NAME}")

    data = json.dumps(
        {
            "host": SERVICE_HOST,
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
    print(f"Starting server on {SERVICE_ADDRESS}")
    server = grpc.aio.server()
    register_services(server)
    register()

    server.add_insecure_port(SERVICE_ADDRESS)
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
