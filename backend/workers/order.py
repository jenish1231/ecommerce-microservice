import json
import os
import signal
import sys

from confluent_kafka import Consumer, KafkaError, KafkaException
from pymongo import MongoClient

KAFKA_BOOTSTRAP_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
MONGODB_URL = os.environ.get("MONGODB_URL", "mongodb://localhost:27017")

mongo_client = MongoClient(MONGODB_URL)
db = mongo_client.ecommerce_read_db

_running = True


def _handle_shutdown(signum, frame):
    global _running
    print("[order-worker] Received shutdown signal, stopping...")
    _running = False


signal.signal(signal.SIGTERM, _handle_shutdown)
signal.signal(signal.SIGINT, _handle_shutdown)


def run_order_consumer():
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "order-cqrs-worker",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": True,
        }
    )

    consumer.subscribe(["order-events-topic"])
    print(f"[order-worker] Subscribed to order-events-topic on {KAFKA_BOOTSTRAP_SERVERS}")

    try:
        while _running:
            msg = consumer.poll(timeout=1.0)

            if msg is None:
                continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    # End of partition — not an error, just informational
                    print(
                        f"[order-worker] Reached end of partition "
                        f"{msg.topic()}[{msg.partition()}] offset {msg.offset()}"
                    )
                elif msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    print(f"[order-worker] Topic not found yet, waiting...")
                else:
                    raise KafkaException(msg.error())
                continue

            try:
                event = json.loads(msg.value().decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                print(f"[order-worker] Failed to decode message: {e}")
                continue

            event_type = event.get("type")
            order_id = event.get("order_id")

            if not event_type or not order_id:
                print(f"[order-worker] Malformed event (missing type or order_id): {event}")
                continue

            print(f"[order-worker] Processing event type={event_type} order_id={order_id}")

            try:
                if event_type == "OrderCreated":
                    db.orders_view.update_one(
                        {"_id": order_id},
                        {
                            "$set": {
                                "user_id": event.get("user_id"),
                                "status": "PENDING",
                                "items": event.get("items", []),
                            }
                        },
                        upsert=True,
                    )
                    print(f"[order-worker] OrderCreated → upserted order {order_id}")

                elif event_type == "InventoryReserved":
                    db.orders_view.update_one(
                        {"_id": order_id},
                        {"$set": {"items": event.get("items", [])}},
                        upsert=True,
                    )
                    print(f"[order-worker] InventoryReserved → updated items for order {order_id}")

                elif event_type == "PaymentSuccessful":
                    db.orders_view.update_one(
                        {"_id": order_id},
                        {
                            "$set": {
                                "status": "PAID",
                                "payment": event.get("payment_info", {}),
                            }
                        },
                        upsert=True,
                    )
                    print(f"[order-worker] PaymentSuccessful → order {order_id} marked PAID")

                else:
                    print(f"[order-worker] Unknown event type: {event_type}")

            except Exception as e:
                print(f"[order-worker] Error processing event {event_type} for order {order_id}: {e}")

    finally:
        consumer.close()
        mongo_client.close()
        print("[order-worker] Consumer closed.")
