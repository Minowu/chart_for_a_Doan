from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional

class AMRSummary(BaseModel):
    """Model cho dữ liệu tổng hợp hàng ngày của AMR"""
    amr_id: str = Field(..., description="ID của AMR")
    date: date = Field(..., description="Ngày tính toán")
    total_operating_time: float = Field(..., description="Tổng thời gian hoạt động (giây)")
    time_with_load: float = Field(..., description="Thời gian có hàng (giây)")
    time_without_load: float = Field(..., description="Thời gian không hàng (giây)")
    load_percentage: float = Field(..., description="Tỷ lệ thời gian có hàng (%)")
    no_load_percentage: float = Field(..., description="Tỷ lệ thời gian không hàng (%)")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

class AMRSummaryResponse(BaseModel):
    """Response model cho API summary"""
    success: bool
    message: str
    data: Optional[AMRSummary] = None
    timestamp: datetime = Field(default_factory=datetime.now) 