from datetime import datetime, date
from typing import List, Optional, Dict, Any
import logging
from ..models.amr_data import AMRData, AMRDataResponse
from ..services.database import db_service

logger = logging.getLogger(__name__)

class AMRService:
    """Service để xử lý dữ liệu AMR"""
    
    def __init__(self):
        self.action_logs_collection = None
        self._initialized = False
    
    async def initialize(self):
        """Khởi tạo service và kết nối database"""
        if not self._initialized:
            await db_service.ensure_connected()
            self.action_logs_collection = db_service.get_collection("action_logs")
            self._initialized = True
    
    async def _ensure_initialized(self):
        """Đảm bảo service đã được khởi tạo"""
        if not self._initialized:
            await self.initialize()
    
    #  Core method để lưu AMR data
    async def save_amr_data(self, amr_data: AMRData) -> bool:
        """Lưu dữ liệu AMR vào MongoDB theo logic status"""
        try:
            await self._ensure_initialized()
            
            current_time = datetime.now()
            
            if amr_data.status == 6:
                # Status 6: Tạo record mới - bắt đầu di chuyển không tải
                data_dict = {
                    "_id" : f"{amr_data.orderId}_{amr_data.subTaskId}_{amr_data.deviceCode}",
                    "orderId": amr_data.orderId,
                    "amrID": amr_data.deviceCode,
                    "start_time_no_load": current_time,
                    "activity": "start_move_no_load",
                    "created_at": current_time,
                    "updated_at": current_time
                }
                
                result = await self.action_logs_collection.insert_one(data_dict)
                logger.info(f"Created new AMR record for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode}")
                return True
                
            elif amr_data.status == 20:
                # Status 20: Update record - kết thúc di chuyển không tải, bắt đầu picking
                filter_query = {
                    "orderId": amr_data.orderId,
                    "amrID": amr_data.deviceCode,
                    "activity": "start_move_no_load"
                }
                
                # Tìm record để tính duration
                existing_record = await self.action_logs_collection.find_one(filter_query)
                if not existing_record:
                    logger.warning(f"Xe chua di lay hang : {amr_data.orderId}, amrID: {amr_data.deviceCode} with status 6")
                    return False
                
                # Tính duration_no_load
                start_time_no_load = existing_record.get("start_time_no_load")
                duration_no_load = (current_time - start_time_no_load).total_seconds() if start_time_no_load else 0
                
                update_data = {
                    "$set": {
                        "end_time_no_load": current_time,
                        "duration_no_load": duration_no_load,
                        "activity": "end_move_no_load",
                        "updated_at": current_time
                    }
                }
                
                result = await self.action_logs_collection.update_one(filter_query, update_data)
                if result.modified_count > 0:
                    logger.info(f"Updated AMR record for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode} - end_move_no_load")
                    return True
                else:
                    logger.warning(f"No record updated for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode}")
                    return False
                    
            elif amr_data.status == 22:
                # Status 22: Update record - kết thúc di chuyển có tải, hoàn thành
                filter_query = {
                    "orderId": amr_data.orderId,
                    "amrID": amr_data.deviceCode,
                    "activity": "end_move_no_load"
                }
                
                # Tìm record để tính duration
                existing_record = await self.action_logs_collection.find_one(filter_query)
                if not existing_record:
                    logger.warning(f"No existing record found for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode} with status 20")
                    return False
                
                # Tính duration_with_load
                end_time_no_load = existing_record.get("end_time_no_load")
                duration_with_load = (current_time - end_time_no_load).total_seconds() if end_time_no_load else 0
                
                #  Tính total duration
                start_time_no_load = existing_record.get("start_time_no_load")
                total_duration = (current_time - start_time_no_load).total_seconds() if start_time_no_load else 0
                
                update_data = {
                    "$set": {
                        "end_time_with_load": current_time,
                        "duration_with_load": duration_with_load,
                        "total_duration": total_duration,  
                        "activity": "complete",
                        "updated_at": current_time
                    }
                }
                
                result = await self.action_logs_collection.update_one(filter_query, update_data)
                if result.modified_count > 0:
                    logger.info(f"Completed AMR record for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode}")
                    return True
                else:
                    logger.warning(f"No record updated for orderId: {amr_data.orderId}, amrID: {amr_data.deviceCode}")
                    return False
            
            else:
                # Các status khác - có thể log hoặc xử lý theo nhu cầu
                logger.info(f"Dont save this {amr_data.status} status - no action taken")
                print("test123")
                return False
                
        except Exception as e:
            logger.error(f"Error saving AMR data: {e}")
            return False
    
    # Lấy dữ liệu AMR theo 1 ngày
    async def get_amr_data_by_date(self, amr_id: str, target_date: date) -> List[Dict[str, Any]]:
        """Lấy dữ liệu AMR theo ngày"""
        try:
            await self._ensure_initialized()
            
            start_date = datetime.combine(target_date, datetime.min.time())
            end_date = datetime.combine(target_date, datetime.max.time())
            
            cursor = self.action_logs_collection.find({
                "amrID": amr_id,  # Đổi từ amr_id thành amrID
                "created_at": {  # Đổi từ timestamp thành created_at
                    "$gte": start_date,
                    "$lte": end_date
                }
            }).sort("created_at", 1)
            
            result = await cursor.to_list(length=None)
            logger.info(f"Retrieved {len(result)} records for AMR {amr_id} on {target_date}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting AMR data by date: {e}")
            return []
    
    # có thể dùng cho danh sách AMR
    async def get_amr_list(self) -> List[str]:
        """Lấy danh sách AMR IDs"""
        try:
            await self._ensure_initialized()
            
            amr_ids = await self.action_logs_collection.distinct("amrID")  # Đổi từ amr_id thành amrID
            return sorted(amr_ids)
            
        except Exception as e:
            logger.error(f"Error getting AMR list: {e}")
            return []
    
    #  có thể dùng cho lấy ngày có data
    async def get_available_dates(self, amr_id: str) -> List[date]:
        """Lấy danh sách ngày có dữ liệu cho AMR"""
        try:
            await self._ensure_initialized()
            
            pipeline = [
                {"$match": {"amrID": amr_id}},  # Đổi từ amr_id thành amrID
                {"$group": {
                    "_id": {
                        "year": {"$year": "$created_at"},  # Đổi từ timestamp thành created_at
                        "month": {"$month": "$created_at"},
                        "day": {"$dayOfMonth": "$created_at"}
                    }
                }},
                {"$sort": {"_id": -1}}
            ]
            
            cursor = self.action_logs_collection.aggregate(pipeline)
            dates = []
            
            async for doc in cursor:
                try:
                    date_obj = date(doc["_id"]["year"], doc["_id"]["month"], doc["_id"]["day"])
                    dates.append(date_obj)
                except (ValueError, KeyError) as e:
                    logger.warning(f"Invalid date data: {doc['_id']}, error: {e}")
                    continue
            
            return sorted(dates, reverse=True)
            
        except Exception as e:
            logger.error(f"Error getting available dates: {e}")
            return []
    
    # có thể dùng cho thống kê
    async def get_statistics(self, amr_id: str, start_date: date, end_date: date) -> Dict[str, Any]:
        """Lấy thống kê AMR trong khoảng thời gian từ action_logs"""
        try:
            await self._ensure_initialized()
            
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())
            
            pipeline = [
                {
                    "$match": {
                        "amrID": amr_id,
                        "created_at": {
                            "$gte": start_datetime,
                            "$lte": end_datetime
                        }
                    }
                },
                {
                    "$group": {
                        "_id": "$activity",
                        "count": {"$sum": 1},
                        "total_duration_no_load": {"$sum": {"$ifNull": ["$duration_no_load", 0]}},
                        "total_duration_with_load": {"$sum": {"$ifNull": ["$duration_with_load", 0]}},
                        "total_duration": {"$sum": {"$ifNull": ["$total_duration", 0]}}
                    }
                }
            ]
            
            cursor = self.action_logs_collection.aggregate(pipeline)
            stats = {}
            
            async for doc in cursor:
                stats[doc["_id"]] = {
                    "count": doc["count"],
                    "total_duration_no_load": doc["total_duration_no_load"],
                    "total_duration_with_load": doc["total_duration_with_load"],
                    "total_duration": doc["total_duration"]
                }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}


# Factory function để lấy AMR service instance
_amr_service_instance = None

def get_amr_service() -> AMRService:
    """Factory function để lấy AMR service instance"""
    global _amr_service_instance
    if _amr_service_instance is None:
        _amr_service_instance = AMRService()
    return _amr_service_instance

# Để backward compatibility
amr_service = get_amr_service()