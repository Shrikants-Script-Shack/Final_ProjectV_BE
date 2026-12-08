"""
Seed script to insert dummy order tracking records into MongoDB.
Idempotent — uses order_id as unique key to avoid duplicates.

Usage:
    cd backend
    python -m app.seed_orders
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

DUMMY_ORDERS = [
    {
        "order_id": "VS-10001",
        "mobile": "+966501234567",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 1, 2026", "description": "Your order has been received"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 1, 2026", "description": "Payment verified"},
            {"label": "Processing", "status": "completed", "date": "Dec 2, 2026", "description": "Order is being prepared"},
            {"label": "Packed", "status": "completed", "date": "Dec 2, 2026", "description": "Package sealed and labelled"},
            {"label": "Shipped", "status": "active", "date": "Dec 3, 2026", "description": "Package is on its way"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "shipped",
    },
    {
        "order_id": "VS-10002",
        "mobile": "+966509876543",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Nov 25, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Nov 25, 2026"},
            {"label": "Processing", "status": "completed", "date": "Nov 26, 2026"},
            {"label": "Packed", "status": "completed", "date": "Nov 26, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Nov 27, 2026"},
            {"label": "Out for Delivery", "status": "completed", "date": "Nov 28, 2026"},
            {"label": "Delivered", "status": "completed", "date": "Nov 28, 2026", "description": "Signed by recipient"},
        ],
        "overall_status": "delivered",
    },
    {
        "order_id": "VS-10003",
        "mobile": "+966551112222",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 5, 2026", "description": "Your order has been received"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Processing", "status": "active", "date": "Dec 6, 2026", "description": "Order is being prepared"},
            {"label": "Packed", "status": "pending"},
            {"label": "Shipped", "status": "pending"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "processing",
    },
    {
        "order_id": "VS-10004",
        "mobile": "+966553334444",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 7, 2026", "description": "Your order has been received"},
            {"label": "Order Confirmed", "status": "active", "date": "Dec 7, 2026", "description": "Awaiting payment confirmation"},
            {"label": "Processing", "status": "pending"},
            {"label": "Packed", "status": "pending"},
            {"label": "Shipped", "status": "pending"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "placed",
    },
    {
        "order_id": "VS-10005",
        "mobile": "+966555556666",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Nov 20, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Nov 20, 2026"},
            {"label": "Processing", "status": "completed", "date": "Nov 21, 2026"},
            {"label": "Packed", "status": "completed", "date": "Nov 21, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Nov 22, 2026"},
            {"label": "Out for Delivery", "status": "completed", "date": "Nov 23, 2026"},
            {"label": "Delivered", "status": "completed", "date": "Nov 23, 2026", "description": "Left at reception"},
        ],
        "overall_status": "delivered",
    },
    {
        "order_id": "VS-10006",
        "mobile": "+966557778888",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 4, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 4, 2026"},
            {"label": "Processing", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Packed", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Dec 6, 2026"},
            {"label": "Out for Delivery", "status": "active", "date": "Dec 7, 2026", "description": "With delivery driver"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "out_for_delivery",
    },
    {
        "order_id": "VS-10007",
        "mobile": "+966559990000",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 3, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 3, 2026"},
            {"label": "Processing", "status": "completed", "date": "Dec 4, 2026"},
            {"label": "Packed", "status": "active", "date": "Dec 5, 2026", "description": "Being packed for shipment"},
            {"label": "Shipped", "status": "pending"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "processing",
    },
    {
        "order_id": "VS-10008",
        "mobile": "+966501112233",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Nov 28, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Nov 28, 2026"},
            {"label": "Processing", "status": "completed", "date": "Nov 29, 2026"},
            {"label": "Packed", "status": "completed", "date": "Nov 29, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Nov 30, 2026"},
            {"label": "Out for Delivery", "status": "completed", "date": "Dec 1, 2026"},
            {"label": "Delivered", "status": "completed", "date": "Dec 1, 2026", "description": "Delivered to doorstep"},
        ],
        "overall_status": "delivered",
    },
    {
        "order_id": "VS-10009",
        "mobile": "+966504445566",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 6, 2026", "description": "Your order has been received"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 6, 2026"},
            {"label": "Processing", "status": "completed", "date": "Dec 7, 2026"},
            {"label": "Packed", "status": "completed", "date": "Dec 7, 2026"},
            {"label": "Shipped", "status": "active", "date": "Dec 8, 2026", "description": "In transit to Jeddah"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "shipped",
    },
    {
        "order_id": "VS-10010",
        "mobile": "+966506677889",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 8, 2026", "description": "Your order has been received"},
            {"label": "Order Confirmed", "status": "pending"},
            {"label": "Processing", "status": "pending"},
            {"label": "Packed", "status": "pending"},
            {"label": "Shipped", "status": "pending"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "placed",
    },
    {
        "order_id": "VS-10011",
        "mobile": "+966508899001",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 2, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 2, 2026"},
            {"label": "Processing", "status": "completed", "date": "Dec 3, 2026"},
            {"label": "Packed", "status": "completed", "date": "Dec 3, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Dec 4, 2026"},
            {"label": "Out for Delivery", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Delivered", "status": "completed", "date": "Dec 5, 2026", "description": "Collected from warehouse"},
        ],
        "overall_status": "delivered",
    },
    {
        "order_id": "VS-10012",
        "mobile": "+966502233445",
        "milestones": [
            {"label": "Order Placed", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Order Confirmed", "status": "completed", "date": "Dec 5, 2026"},
            {"label": "Processing", "status": "completed", "date": "Dec 6, 2026"},
            {"label": "Packed", "status": "completed", "date": "Dec 6, 2026"},
            {"label": "Shipped", "status": "completed", "date": "Dec 7, 2026"},
            {"label": "Out for Delivery", "status": "active", "date": "Dec 8, 2026", "description": "Arriving today in Dammam"},
            {"label": "Delivered", "status": "pending"},
        ],
        "overall_status": "out_for_delivery",
    },
]


async def seed():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.DATABASE_NAME]
    collection = db["order_tracking"]

    inserted = 0
    skipped = 0

    for order in DUMMY_ORDERS:
        existing = await collection.find_one({"order_id": order["order_id"]})
        if existing:
            skipped += 1
        else:
            await collection.insert_one(order)
            inserted += 1

    # Create index on order_id + mobile for fast lookups
    await collection.create_index([("order_id", 1), ("mobile", 1)])

    print(f"Seed complete: {inserted} inserted, {skipped} skipped (already exist)")
    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
