from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
from ..services.activity_service import activity_service

router = APIRouter(prefix="/api", tags=["AMR Activities"])

@router.get("/amrs/total-duration")
async def get_total_duration(
    start_time: datetime = Query(..., description="Thời gian bắt đầu (YYYY-MM-DD HH:MM:SS)"),
    end_time: datetime = Query(..., description="Thời gian kết thúc (YYYY-MM-DD HH:MM:SS)"),
    amr_ids: Optional[str] = Query(None, description="Danh sách AMR IDs, phân cách bằng dấu phẩy (1,2,3)")
):
    try:
        # Validation
        if start_time > end_time:
            raise HTTPException(status_code=400, detail="start_time phải nhỏ hơn end_time")
        
        # Parse amr_ids
        amr_id_list = None
        if amr_ids:
            amr_id_list = [amr_id.strip() for amr_id in amr_ids.split(",") if amr_id.strip()]
        
        # Lấy tổng duration
        result = await activity_service.get_total_duration(
        start_time=start_time,
        end_time=end_time,
        amr_ids=amr_id_list
        )

        return {
            "success": True,
            "message": "Tính tổng duration thành công.",
            "data": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")