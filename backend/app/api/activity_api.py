from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import date
from ..models.activity_response import ActivitiesResponse, ActivityData
from ..services.activity_service import activity_service

router = APIRouter(prefix="/api", tags=["AMR Activities"])

@router.get("/amrs/activities", response_model=ActivitiesResponse)
async def get_amr_activities(
    start_date: date = Query(..., description="Ngày bắt đầu (YYYY-MM-DD)"),
    end_date: date = Query(..., description="Ngày kết thúc (YYYY-MM-DD)"),
    amr_ids: Optional[str] = Query(None, description="Danh sách AMR IDs, phân cách bằng dấu phẩy (1,2,3)"),
    group_by: str = Query("day", regex="^(hour|day|week|month)$", description="Cách nhóm: hour, day, week, month")
):
    """
    API linh hoạt để lấy dữ liệu hoạt động AMR
    
    - **start_date**: Ngày bắt đầu (YYYY-MM-DD)
    - **end_date**: Ngày kết thúc (YYYY-MM-DD)
    - **amr_ids**: Danh sách AMR IDs (tùy chọn), phân cách bằng dấu phẩy
    - **group_by**: Cách nhóm dữ liệu (hour/day/week/month), mặc định là 'day'
    """
    try:
        # Validation dates
        if start_date > end_date:
            raise HTTPException(status_code=400, detail="start_date phải nhỏ hơn hoặc bằng end_date")
        
        # Parse amr_ids
        amr_id_list = None
        if amr_ids:
            amr_id_list = [amr_id.strip() for amr_id in amr_ids.split(",") if amr_id.strip()]
        
        # Lấy dữ liệu
        activities_data = await activity_service.get_activities(
            start_date=start_date,
            end_date=end_date,
            amr_ids=amr_id_list,
            group_by=group_by
        )
        
        # Tạo summary
        summary = await activity_service.get_activities_summary(activities_data)
        
        # Convert to Pydantic models
        activity_models = [ActivityData(**data) for data in activities_data]
        
        return ActivitiesResponse(
            success=True,
            message=f"Lấy dữ liệu hoạt động thành công. Tìm thấy {len(activities_data)} bản ghi.",
            data=activity_models,
            summary=summary
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")