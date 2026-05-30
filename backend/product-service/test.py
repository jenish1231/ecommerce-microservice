import time
from kazoo.client import KazooClient
from kazoo.client import KazooState

# 1. Connect to ZooKeeper
zk = KazooClient(hosts="127.0.0.1:2181")
zk.start()

TEST_PATH = "/services/product-service"

# Ensure the node exists before watching
zk.ensure_path(TEST_PATH)


# 2. Define the Watcher
# Note: The watcher triggers immediately upon registration, then on every change.
@zk.DataWatch(TEST_PATH)
def my_watcher(data, stat, event=None):
    if data:
        print(f"🔔 Watcher Triggered! Data: {data.decode('utf-8')}")
    else:
        print("🔔 Watcher Triggered! Node is empty or deleted.")

    if event:
        print(f"   Event Type: {event.type}")


# 3. Simulate External Updates
try:
    print("🚀 Starting Test. Updating node 3 times...")
    for i in range(1, 4):
        time.sleep(2)
        new_val = f"Update-{i}"
        print(f"📝 Writing to ZK: {new_val}")
        zk.set(TEST_PATH, new_val.encode("utf-8"))

    time.sleep(1)
    print("✅ Test complete. Closing connection.")
finally:
    zk.stop()
    zk.close()
