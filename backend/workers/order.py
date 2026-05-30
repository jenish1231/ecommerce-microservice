import json
from pymongo import MongoClient


mongo_client = MongoClient("mongodb://localhost:27017")
db = mongo_client.ecommerce_read_db

consumer = KafkaConsumer("order-events-topic")

for message in consumer:
    event = json.loads(message.value.decode("utf-8"))
    event_type = event["type"]
    order_id = event["order_id"]

    if event_type == "OrderCreated":
        db.orders_view.update_one(
            {"_id": order_id},
            {"$set": {"user_id": event["user_id"], "status": "PENDING"}},
            upsert=True,
        )

    elif event_type == "InventoryReserved":
        db.orders_view.update_one(
            {"_id": order_id}, {"$set": {"items": event["items"]}}, upsert=True
        )

    elif event_type == "PaymentSuccessful":
        db.orders_view.update_one(
            {"_id": order_id},
            {"$set": {"status": "PAID", "payment": event["payment_info"]}},
            upsert=True,
        )
