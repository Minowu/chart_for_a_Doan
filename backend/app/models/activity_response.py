from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ActivityData(BaseModel):
    """Dữ liệu hoạt động của một AMR trong một khoảng thời gian"""
    amr_id: str = Field(..., description="ID của AMR")
    period: str = Field(..., description="Khoảng thời gian (YYYY-MM-DD hoặc YYYY-MM-DD HH:mm)")
    total_duration_seconds: float = Field(..., description="Tổng thời gian hoạt động (giây)")
    move_no_load_seconds: float = Field(..., description="Thời gian di chuyển không tải (giây)")
    move_with_load_seconds: float = Field(..., description="Thời gian di chuyển có tải (giây)")
    move_no_load_percentage: float = Field(..., description="Tỷ lệ % thời gian di chuyển không tải")
    move_with_load_percentage: float = Field(..., description="Tỷ lệ % thời gian di chuyển có tải")
    completed_tasks: int = Field(..., description="Số task hoàn thành")

class ActivitiesResponse(BaseModel):
    """Response cho API activities"""
    success: bool = Field(..., description="Trạng thái thành công")
    message: str = Field(..., description="Thông báo")
    data: List[ActivityData] = Field(..., description="Dữ liệu hoạt động")
    summary: dict = Field(..., description="Tổng hợp chung")