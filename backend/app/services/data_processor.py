from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Tuple
from loguru import logger
from ..models.amr_data import ActionName, ActionStatus
from ..services.amr_service import amr_service

class DataProcessor:
    """Service để xử lý và tính toán dữ liệu AMR"""
    
    def __init__(self):
        # Định nghĩa các hành động có hàng
        self.load_actions = {
            ActionName.LOADING,
            ActionName.MOVING_WITH_LOAD,
            ActionName.UNLOADING
        }
        
        # Định nghĩa các hành động không hàng
        self.no_load_actions = {
            ActionName.MOVING_EMPTY,
            ActionName.IDLE,
            ActionName.CHARGING,
            ActionName.ERROR
        }
    
    async def process_daily_data(self, amr_id: str, target_date: date) -> Dict[str, Any]:
        """Xử lý dữ liệu hàng ngày và tính toán thời gian"""
        try:
            # Lấy dữ liệu raw từ database
            raw_data = await amr_service.get_amr_data_by_date(amr_id, target_date)
            
            if not raw_data:
                logger.warning(f"Không có dữ liệu cho AMR {amr_id} ngày {target_date}")
                return None
            
            # Tính toán thời gian
            time_with_load, time_without_load = self._calculate_time_periods(raw_data)
            
            # Tính tổng thời gian hoạt động
            total_operating_time = time_with_load + time_without_load
            
            if total_operating_time == 0:
                logger.warning(f"Tổng thời gian hoạt động = 0 cho AMR {amr_id}")
                return None
            
            # Tính tỷ lệ phần trăm
            load_percentage = (time_with_load / total_operating_time) * 100
            no_load_percentage = (time_without_load / total_operating_time) * 100
            
            # Tạo summary data
            summary_data = {
                "amr_id": amr_id,
                "date": target_date,
                "total_operating_time": total_operating_time,
                "time_with_load": time_with_load,
                "time_without_load": time_without_load,
                "load_percentage": round(load_percentage, 2),
                "no_load_percentage": round(no_load_percentage, 2),
                "created_at": datetime.now()
            }
            
            # Lưu vào database
            await amr_service.save_summary(summary_data)
            
            logger.info(f"Đã xử lý dữ liệu cho AMR {amr_id} ngày {target_date}")
            return summary_data
            
        except Exception as e:
            logger.error(f"Lỗi xử lý dữ liệu: {e}")
            return None
    
    def _calculate_time_periods(self, raw_data: List[Dict[str, Any]]) -> Tuple[float, float]:
        """Tính toán thời gian có hàng và không hàng"""
        time_with_load = 0.0
        time_without_load = 0.0
        
        # Sắp xếp dữ liệu theo thời gian
        sorted_data = sorted(raw_data, key=lambda x: x["timestamp"])
        
        # Theo dõi trạng thái hiện tại
        current_action = None
        action_start_time = None
        is_currently_loaded = False
        
        for i, event in enumerate(sorted_data):
            action_name = event["action_name"]
            action_status = event["action_status"]
            timestamp = event["timestamp"]
            
            # Xử lý bắt đầu hành động
            if action_status in [ActionStatus.START, ActionStatus.COMPLETE]:
                # Kết thúc hành động trước đó nếu có
                if current_action and action_start_time:
                    duration = (timestamp - action_start_time).total_seconds()
                    
                    if current_action in self.load_actions:
                        time_with_load += duration
                    elif current_action in self.no_load_actions:
                        time_without_load += duration
                
                # Bắt đầu hành động mới
                current_action = action_name
                action_start_time = timestamp
                
                # Cập nhật trạng thái có hàng
                if action_name in self.load_actions:
                    is_currently_loaded = True
                elif action_name in self.no_load_actions:
                    is_currently_loaded = False
            
            # Xử lý kết thúc hành động
            elif action_status in [ActionStatus.END, ActionStatus.FAILED]:
                if current_action and action_start_time:
                    duration = (timestamp - action_start_time).total_seconds()
                    
                    if current_action in self.load_actions:
                        time_with_load += duration
                    elif current_action in self.no_load_actions:
                        time_without_load += duration
                
                current_action = None
                action_start_time = None
        
        # Xử lý hành động cuối cùng nếu chưa kết thúc
        if current_action and action_start_time:
            # Giả sử kết thúc vào cuối ngày hoặc event cuối cùng
            end_time = sorted_data[-1]["timestamp"] if sorted_data else datetime.now()
            duration = (end_time - action_start_time).total_seconds()
            
            if current_action in self.load_actions:
                time_with_load += duration
            elif current_action in self.no_load_actions:
                time_without_load += duration
        
        return time_with_load, time_without_load
    
    async def process_all_amrs_daily(self, target_date: date = None):
        """Xử lý dữ liệu cho tất cả AMR trong một ngày"""
        if target_date is None:
            target_date = date.today()
        
        try:
            # Lấy danh sách tất cả AMR
            amr_list = await amr_service.get_amr_list()
            
            processed_count = 0
            for amr_id in amr_list:
                result = await self.process_daily_data(amr_id, target_date)
                if result:
                    processed_count += 1
            
            logger.info(f"Đã xử lý dữ liệu cho {processed_count}/{len(amr_list)} AMR ngày {target_date}")
            
        except Exception as e:
            logger.error(f"Lỗi xử lý dữ liệu hàng loạt: {e}")
    
    def get_action_category(self, action_name: str) -> str:
        """Phân loại hành động"""
        if action_name in self.load_actions:
            return "with_load"
        elif action_name in self.no_load_actions:
            return "without_load"
        else:
            return "unknown"

# Global data processor instance
data_processor = DataProcessor() 