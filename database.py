# database.py
from motor.motor_asyncio import AsyncIOMotorClient
from config import get_settings

settings = get_settings()

client: AsyncIOMotorClient = None
db = None


async def connect_db():
    global client, db
    client = AsyncIOMotorClient(settings.mongo_uri)
    db = client.mumzworld
    # Create text index on products if not exists
    await db.products.create_index(
        [("name", "text"), ("description", "text"), ("tags", "text"),
         ("brand", "text"), ("name_ar", "text")],
        name="product_text_index",
        default_language="none"   # support Arabic
    )
    print("✅ Connected to MongoDB")


async def disconnect_db():
    global client
    if client:
        client.close()
        print("🔌 Disconnected from MongoDB")


def get_db():
    return db
