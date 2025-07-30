from datetime import datetime, date
from typing import List, Optional, Dict, Any
from loguru import logger
from ..models.amr_data import AMRData, ActionName
from ..services.database import db_service

class AMRService:
    """Service để xử lý dữ liệu AMR"""
    
    def __init__(self):
        self.action_logs_collection = db_service.get_collection("action_logs")
        self.summary_collection = db_service.get_collection("amr_daily_summary")
    
    async def save_amr_data(self, amr_data: AMRData) -> bool:
        """Lưu dữ liệu AMR vào MongoDB"""
        try:
            # Chuyển đổi Pydantic model thành dict
            data_dict = amr_data.dict()
            data_dict["created_at"] = datetime.now()
            
            # Kiểm tra dữ liệu trùng lặp
            existing = await self.action_logs_collection.find_one({
                "task_id": amr_data.task_id,
                "amr_id": amr_data.amr_id,
                "action_name": amr_data.action_name,
                "action_status": amr_data.action_status,
                "timestamp": amr_data.timestamp
            })
            
            if existing:
                logger.warning(f"Dữ liệu trùng lặp: {amr_data.task_id}")
                return False
            
            # Lưu dữ liệu
            result = await self.action_logs_collection.insert_one(data_dict)
            logger.info(f"Đã lưu dữ liệu AMR: {result.inserted_id}")
            return True
            
        except Exception as e:
            logger.error(f"Lỗi lưu dữ liệu AMR: {e}")
            return False
    
    async def get_amr_data_by_date(self, amr_id: str, target_date: date) -> List[Dict[str, Any]]:
        """Lấy dữ liệu AMR theo ngày"""
        try:
            start_date = datetime.combine(target_date, datetime.min.time())
            end_date = datetime.combine(target_date, datetime.max.time())
            
            cursor = self.action_logs_collection.find({
                "amr_id": amr_id,
                "timestamp": {
                    "$gte": start_date,
                    "$lte": end_date
                }
            }).sort("timestamp", 1)
            
            data = await cursor.to_list(length=None)
            logger.info(f"Lấy được {len(data)} records cho AMR {amr_id} ngày {target_date}")
            return data
            
        except Exception as e:
            logger.error(f"Lỗi lấy dữ liệu AMR: {e}")
            return []
    
    async def get_amr_list(self) -> List[str]:
        """Lấy danh sách tất cả AMR IDs"""
        try:
            amr_ids = await self.action_logs_collection.distinct("amr_id")
            return sorted(amr_ids)
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách AMR: {e}")
            return []
    
    async def get_available_dates(self, amr_id: str) -> List[date]:
        """Lấy danh sách ngày có dữ liệu cho AMR"""
        try:
            pipeline = [
                {"$match": {"amr_id": amr_id}},
                {"$group": {
                    "_id": {
                        "year": {"$year": "$timestamp"},
                        "month": {"$month": "$timestamp"},
                        "day": {"$dayOfMonth": "$timestamp"}
                    }
                }},
                {"$sort": {"_id": -1}}
            ]
            
            cursor = self.action_logs_collection.aggregate(pipeline)
            dates = []
            
            async for doc in cursor:
                date_obj = date(doc["_id"]["year"], doc["_id"]["month"], doc["_id"]["day"])
                dates.append(date_obj)
            
            return sorted(dates, reverse=True)
            
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách ngày: {e}")
            return []
    
    async def save_summary(self, summary_data: Dict[str, Any]) -> bool:
        """Lưu dữ liệu tổng hợp"""
        try:
            # Sử dụng upsert để cập nhật hoặc tạo mới
            result = await self.summary_collection.update_one(
                {
                    "amr_id": summary_data["amr_id"],
                    "date": summary_data["date"]
                },
                {
                    "$set": {
                        **summary_data,
                        "updated_at": datetime.now()
                    }
                },
                upsert=True
            )
            
            logger.info(f"Đã lưu/cập nhật summary cho AMR {summary_data['amr_id']}")
            return True
            
        except Exception as e:
            logger.error(f"Lỗi lưu summary: {e}")
            return False
    
    async def get_summary(self, amr_id: str, target_date: date) -> Optional[Dict[str, Any]]:
        """Lấy dữ liệu tổng hợp"""
        try:
            summary = await self.summary_collection.find_one({
                "amr_id": amr_id,
                "date": target_date
            })
            
            if summary:
                summary["_id"] = str(summary["_id"])
            
            return summary
            
        except Exception as e:
            logger.error(f"Lỗi lấy summary: {e}")
            return None

# Global AMR service instance
amr_service = AMRService() 