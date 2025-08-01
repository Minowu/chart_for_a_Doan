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
    
    def _get_date_group_format(self, group_by: str):
        """Lấy format nhóm theo thời gian cho MongoDB aggregation"""
        formats = {
            "hour": {
                "year": {"$year": "$created_at"},
                "month": {"$month": "$created_at"},
                "day": {"$dayOfMonth": "$created_at"},
                "hour": {"$hour": "$created_at"}
            },
            "day": {
                "year": {"$year": "$created_at"},
                "month": {"$month": "$created_at"},
                "day": {"$dayOfMonth": "$created_at"}
            },
            "week": {
                "year": {"$isoWeekYear": "$created_at"},
                "week": {"$isoWeek": "$created_at"}
            },
            "month": {
                "year": {"$year": "$created_at"},
                "month": {"$month": "$created_at"}
            }
        }
        return formats.get(group_by, formats["day"])
    
    def _format_period_string(self, group_data: dict, group_by: str) -> str:
        """Tạo chuỗi period từ dữ liệu nhóm"""
        if group_by == "hour":
            return f"{group_data['year']:04d}-{group_data['month']:02d}-{group_data['day']:02d} {group_data['hour']:02d}:00"
        elif group_by == "day":
            return f"{group_data['year']:04d}-{group_data['month']:02d}-{group_data['day']:02d}"
        elif group_by == "week":
            return f"{group_data['year']:04d}-W{group_data['week']:02d}"
        elif group_by == "month":
            return f"{group_data['year']:04d}-{group_data['month']:02d}"
        return str(group_data)
    
    async def get_activities(self, 
                           start_date: date, 
                           end_date: date,
                           amr_ids: Optional[List[str]] = None,
                           group_by: str = "day") -> List[Dict[str, Any]]:
        """Lấy dữ liệu hoạt động AMR với các tham số lọc và nhóm"""
        try:
            await self._ensure_initialized()
            
            # Chuyển date thành datetime
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())
            
            # Tạo match stage
            match_stage = {
                "created_at": {
                    "$gte": start_datetime,
                    "$lte": end_datetime
                },
                "activity": "complete"  # Chỉ lấy các task đã hoàn thành
            }
            
            # Thêm filter theo amr_ids nếu có
            if amr_ids:
                match_stage["amrID"] = {"$in": amr_ids}
            
            # Tạo group format
            date_group = self._get_date_group_format(group_by)
            
            # Pipeline aggregation
            pipeline = [
                {"$match": match_stage},
                {
                    "$group": {
                        "_id": {
                            "amr_id": "$amrID",
                            "period": date_group
                        },
                        "total_duration_seconds": {"$sum": "$total_duration"},
                        "move_no_load_seconds": {"$sum": "$duration_no_load"},
                        "move_with_load_seconds": {"$sum": "$duration_with_load"},
                        "completed_tasks": {"$sum": 1}
                    }
                },
                {
                    "$project": {
                        "amr_id": "$_id.amr_id",
                        "period_data": "$_id.period",
                        "total_duration_seconds": 1,
                        "move_no_load_seconds": 1,
                        "move_with_load_seconds": 1,
                        "completed_tasks": 1,
                        "move_no_load_percentage": {
                            "$cond": {
                                "if": {"$eq": ["$total_duration_seconds", 0]},
                                "then": 0,
                                "else": {
                                    "$multiply": [
                                        {"$divide": ["$move_no_load_seconds", "$total_duration_seconds"]},
                                        100
                                    ]
                                }
                            }
                        },
                        "move_with_load_percentage": {
                            "$cond": {
                                "if": {"$eq": ["$total_duration_seconds", 0]},
                                "then": 0,
                                "else": {
                                    "$multiply": [
                                        {"$divide": ["$move_with_load_seconds", "$total_duration_seconds"]},
                                        100
                                    ]
                                }
                            }
                        }
                    }
                },
                {"$sort": {"amr_id": 1, "period_data": 1}}
            ]
            
            cursor = self.action_logs_collection.aggregate(pipeline)
            results = []
            
            async for doc in cursor:
                # Format period string
                period_str = self._format_period_string(doc["period_data"], group_by)
                
                result_data = {
                    "amr_id": doc["amr_id"],
                    "period": period_str,
                    "total_duration_seconds": round(doc["total_duration_seconds"], 2),
                    "move_no_load_seconds": round(doc["move_no_load_seconds"], 2),
                    "move_with_load_seconds": round(doc["move_with_load_seconds"], 2),
                    "move_no_load_percentage": round(doc["move_no_load_percentage"], 2),
                    "move_with_load_percentage": round(doc["move_with_load_percentage"], 2),
                    "completed_tasks": doc["completed_tasks"]
                }
                results.append(result_data)
            
            logger.info(f"Retrieved {len(results)} activity records")
            return results
            
        except Exception as e:
            logger.error(f"Error getting activities: {e}")
            return []
    
    async def get_activities_summary(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Tạo tổng hợp từ dữ liệu activities"""
        if not data:
            return {}
        
        total_duration = sum(item["total_duration_seconds"] for item in data)
        total_no_load = sum(item["move_no_load_seconds"] for item in data)
        total_with_load = sum(item["move_with_load_seconds"] for item in data)
        total_tasks = sum(item["completed_tasks"] for item in data)
        
        unique_amrs = len(set(item["amr_id"] for item in data))
        unique_periods = len(set(item["period"] for item in data))
        
        return {
            "total_duration_seconds": round(total_duration, 2),
            "total_move_no_load_seconds": round(total_no_load, 2),
            "total_move_with_load_seconds": round(total_with_load, 2),
            "total_completed_tasks": total_tasks,
            "unique_amrs": unique_amrs,
            "unique_periods": unique_periods,
            "average_duration_per_task": round(total_duration / total_tasks, 2) if total_tasks > 0 else 0,
            "overall_no_load_percentage": round((total_no_load / total_duration) * 100, 2) if total_duration > 0 else 0,
            "overall_with_load_percentage": round((total_with_load / total_duration) * 100, 2) if total_duration > 0 else 0
        }

# Factory function
_activity_service_instance = None

def get_activity_service() -> ActivityService:
    """Factory function để lấy Activity service instance"""
    global _activity_service_instance
    if _activity_service_instance is None:
        _activity_service_instance = ActivityService()
    return _activity_service_instance

activity_service = get_activity_service()