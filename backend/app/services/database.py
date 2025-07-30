import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from loguru import logger
from typing import Optional

class DatabaseService:
    """Service để quản lý kết nối MongoDB"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database = None
        
    async def connect(self):
        """Kết nối đến MongoDB"""
        try:
            mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
            database_name = os.getenv("MONGODB_DATABASE", "amr_analytics")
            
            self.client = AsyncIOMotorClient(mongodb_url)
            self.database = self.client[database_name]
            
            # Tạo indexes cho tối ưu hiệu suất
            await self._create_indexes()
            
            logger.info(f"Kết nối MongoDB thành công: {database_name}")
            
        except Exception as e:
            logger.error(f"Lỗi kết nối MongoDB: {e}")
            raise
    
    async def disconnect(self):
        """Đóng kết nối MongoDB"""
        if self.client:
            self.client.close()
            logger.info("Đã đóng kết nối MongoDB")
    
    async def _create_indexes(self):
        """Tạo các indexes cần thiết"""
        try:
            # Indexes cho action_logs collection
            await self.database.action_logs.create_index([
                ("amr_id", ASCENDING),
                ("timestamp", DESCENDING)
            ])
            
            await self.database.action_logs.create_index([
                ("task_id", ASCENDING)
            ])
            
            await self.database.action_logs.create_index([
                ("action_name", ASCENDING)
            ])
            
            # Indexes cho amr_daily_summary collection
            await self.database.amr_daily_summary.create_index([
                ("amr_id", ASCENDING),
                ("date", DESCENDING)
            ], unique=True)
            
            logger.info("Đã tạo indexes thành công")
            
        except Exception as e:
            logger.error(f"Lỗi tạo indexes: {e}")
    
    def get_collection(self, collection_name: str):
        """Lấy collection từ database"""
        return self.database[collection_name]

# Global database service instance
db_service = DatabaseService() 