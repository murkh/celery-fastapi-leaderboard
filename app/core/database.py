from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from typing import Optional


class Database:
    """Database connection manager for MongoDB."""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database = None
    
    async def connect(self):
        """Connect to MongoDB."""
        try:
            # Create MongoDB connection string
            if settings.redis_password:
                connection_string = f"mongodb://{settings.mongo_user}:{settings.redis_password}@{settings.mongo_host}:{settings.mongo_port}"
            else:
                connection_string = f"mongodb://{settings.mongo_host}:{settings.mongo_port}"
            
            self.client = AsyncIOMotorClient(connection_string)
            self.database = self.client[settings.mongo_database]
            
            # Test connection
            await self.client.admin.command('ping')
            print("✅ Connected to MongoDB successfully")
            
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    async def close(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            print("🔌 MongoDB connection closed")
    
    def get_collection(self, collection_name: str):
        """Get a MongoDB collection."""
        if not self.database:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.database[collection_name]


# Global database instance
database = Database()
