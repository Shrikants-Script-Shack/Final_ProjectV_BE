from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB and verify connectivity."""
    global client, db
    client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        minPoolSize=5,
        maxPoolSize=20,
        maxIdleTimeMS=45000,
        serverSelectionTimeoutMS=5000,
    )
    db = client[settings.DATABASE_NAME]
    # Verify connection
    await client.admin.command("ping")
    # Ensure indexes (idempotent)
    await db["users"].create_index("email", unique=True)
    await db["customer_orders"].create_index("customer.email")
    await db["customer_orders"].create_index("order_id", unique=True)
    await db["order_tracking"].create_index("order_id", unique=True)
    print(f"Connected to MongoDB database: {settings.DATABASE_NAME}")


async def close_db():
    """Close the MongoDB connection."""
    global client
    if client:
        client.close()
        print("MongoDB connection closed")


def get_collection(name: str):
    """Get a MongoDB collection by name."""
    return db[name]
