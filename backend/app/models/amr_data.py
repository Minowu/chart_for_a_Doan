from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class ActionStatus(str, Enum):
    START = "start"
    END = "end"
    COMPLETE = "complete"
    FAILED = "failed"

class ActionName(str, Enum):
    # Các hành động có hàng
    LOADING = "loading"
    MOVING_WITH_LOAD = "moving_with_load"
    UNLOADING = "unloading"
    
    # Các hành động không hàng
    MOVING_EMPTY = "moving_empty"
    IDLE = "idle"
    CHARGING = "charging"
    ERROR = "error"

class AMRData(BaseModel):
    """Model cho dữ liệu nhận từ ICS"""
    task_id: str = Field(..., description="ID của task")
    amr_id: str = Field(..., description="ID của AMR")
    action_name: ActionName = Field(..., description="Tên hành động")
    action_status: ActionStatus = Field(..., description="Trạng thái hành động")
    timestamp: datetime = Field(..., description="Thời gian sự kiện")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class AMRDataResponse(BaseModel):
    """Response model cho API"""
    success: bool
    message: str
    data: Optional[AMRData] = None
    timestamp: datetime = Field(default_factory=datetime.now) 