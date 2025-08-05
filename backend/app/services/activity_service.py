from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
import logging
from ..services.database import db_service

logger = logging.getLogger(__name__)

class ActivityService:
    """Service để xử lý dữ liệu hoạt động AMR"""
    
    def __init__(self):
        self.action_logs_collection = None
        self._initialized = False
    
    async def initialize(self):
        """Khởi tạo service"""
        if not self._initialized:
            await db_service.ensure_connected()
            self.action_logs_collection = db_service.get_collection("action_logs")
            self._initialized = True
    
    async def _ensure_initialized(self):
        """Đảm bảo service đã được khởi tạo"""
        if not self._initialized:
            await self.initialize()
    
    async def get_total_duration(
        self,
        start_time: datetime, 
        end_time: datetime,
        amr_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
       
        try:
            await self._ensure_initialized()

            # Tạo điều kiện lọc dữ liệu
            match_stage = {
                "created_at": {"$gte": start_time, "$lte": end_time},
                "activity": "complete"
            }

            if amr_ids:
                match_stage["amrID"] = {"$in": amr_ids}

            # Pipeline để tổng hợp theo từng amrID
            pipeline = [
                {"$match": match_stage},
                {
                    "$group": {
                        "_id": "$amrID",  # Nhóm theo amrID
                        "duration_with_no_load": {"$sum": "$duration_no_load"},
                        "duration_with_load": {"$sum": "$duration_with_load"},
                        "total_duration": {"$sum": "$total_duration"},
                        "total_tasks": {"$sum": 1}
                    }
                }
            ]

            cursor = self.action_logs_collection.aggregate(pipeline)
            result = await cursor.to_list(length=None)

            # Format kết quả trả về
            formatted = []
            for item in result:
                formatted.append({
                    "amrID": item["_id"],
                    "duration_with_no_load": round(item.get("duration_with_no_load", 0), 2),
                    "duration_with_load": round(item.get("duration_with_load", 0), 2),
                    "total_duration": round(item.get("total_duration", 0), 2),
                    "total_tasks": item.get("total_tasks", 0),
                    "time_range": {
                        "start_time": start_time.isoformat(),
                        "end_time": end_time.isoformat()
                    }
                })
                print(item)
            return formatted

        except Exception as e:
            logger.error(f"Error getting total duration per AMR: {e}")
            return []


# Singleton
activity_service = ActivityService()