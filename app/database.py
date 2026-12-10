from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB and verify connectivity."""
    global client, db
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.DATABASE_NAME]
    # Verify connection
    await client.admin.command("ping")
    # Ensure indexes
    await db["users"].create_index("email", unique=True)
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
