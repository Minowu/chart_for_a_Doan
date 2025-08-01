import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from typing import Optional

class DatabaseService:
    """Service để quản lý kết nối MongoDB"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database = None
        self._connected = False
    
    async def connect(self):
        """Kết nối đến MongoDB"""
        try:
            # Get env variables with default values
            mongodb_url = "mongodb+srv://cong:123@cluster0.odgdrrk.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
            database_name = "test"
            
            self.client = AsyncIOMotorClient(mongodb_url)
            self.database = self.client[database_name]
            
            # Test connection
            await self.client.admin.command('ping')
            
            # Tạo indexes cho tối ưu hiệu suất
            await self._create_indexes()
            
            self._connected = True
            print(f"Connected to MongoDB: {database_name}")
            
        except Exception as e:
            print(f"Failed to connect to MongoDB: {e}")
            raise
    
    async def disconnect(self):
        """Ngắt kết nối MongoDB"""
        if self.client:
            self.client.close()
            self._connected = False
            print("Disconnected from MongoDB")
    
    async def _create_indexes(self):
        """Tạo các indexes cần thiết"""
        try:
           # Indexes cho action_logs collection
            await self.database.action_logs.create_index([
                ("orderId", ASCENDING),
                ("amrID", ASCENDING)
            ])
            
            await self.database.action_logs.create_index([
                ("amrID", ASCENDING),
                ("created_at", DESCENDING)
            ])
            
            await self.database.action_logs.create_index([
                ("activity", ASCENDING)
            ])
            

            print("Database indexes created successfully")
            
        except Exception as e:
            print(f"Failed to create indexes: {e}")
            raise
    
    def get_collection(self, collection_name: str):
        """Lấy collection từ database"""
        if not self._connected or self.database is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.database[collection_name]
    
    async def ensure_connected(self):
        """Đảm bảo database đã được kết nối"""
        if not self._connected:
            await self.connect()
    
    @property
    def is_connected(self) -> bool:
        """Kiểm tra trạng thái kết nối"""
        return self._connected

# Singleton instance
db_service = DatabaseService()