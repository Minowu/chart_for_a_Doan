from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional, List
from datetime import date
import os
from loguru import logger

from ..models.amr_data import AMRData, AMRDataResponse
from ..models.amr_summary import AMRSummaryResponse
from ..models.api_response import APIResponse
from ..services.amr_service import amr_service
from ..services.data_processor import data_processor

router = APIRouter(prefix="/api", tags=["AMR"])

async def verify_api_key(x_api_key: str = Header(None)):
    """Xác thực API key"""
    expected_key = os.getenv("API_KEY", "your-secret-api-key-here")
    if x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

@router.post("/amr_data", response_model=AMRDataResponse)
async def receive_amr_data(
    amr_data: AMRData,
    api_key: str = Depends(verify_api_key)
):
    """Nhận dữ liệu từ ICS system"""
    try:
        # Lưu dữ liệu vào MongoDB
        success = await amr_service.save_amr_data(amr_data)
        
        if success:
            logger.info(f"Đã nhận dữ liệu từ ICS: {amr_data.task_id}")
            return AMRDataResponse(
                success=True,
                message="Dữ liệu đã được lưu thành công",
                data=amr_data
            )
        else:
            logger.warning(f"Dữ liệu trùng lặp hoặc lỗi: {amr_data.task_id}")
            return AMRDataResponse(
                success=False,
                message="Dữ liệu trùng lặp hoặc có lỗi xảy ra",
                data=amr_data
            )
            
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu AMR: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/amr_summary/{amr_id}/{target_date}", response_model=AMRSummaryResponse)
async def get_amr_summary(
    amr_id: str,
    target_date: date,
    api_key: str = Depends(verify_api_key)
):
    """Lấy dữ liệu tổng hợp cho AMR trong một ngày"""
    try:
        # Kiểm tra xem đã có summary chưa
        summary = await amr_service.get_summary(amr_id, target_date)
        
        if not summary:
            # Nếu chưa có, tính toán mới
            logger.info(f"Tính toán dữ liệu cho AMR {amr_id} ngày {target_date}")
            summary = await data_processor.process_daily_data(amr_id, target_date)
        
        if summary:
            return AMRSummaryResponse(
                success=True,
                message="Dữ liệu tổng hợp",
                data=summary
            )
        else:
            return AMRSummaryResponse(
                success=False,
                message="Không có dữ liệu cho AMR và ngày được chọn"
            )
            
    except Exception as e:
        logger.error(f"Lỗi lấy summary: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/amr_list", response_model=APIResponse)
async def get_amr_list(api_key: str = Depends(verify_api_key)):
    """Lấy danh sách tất cả AMR"""
    try:
        amr_list = await amr_service.get_amr_list()
        
        return APIResponse(
            success=True,
            message="Danh sách AMR",
            data=amr_list
        )
        
    except Exception as e:
        logger.error(f"Lỗi lấy danh sách AMR: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/amr_dates/{amr_id}", response_model=APIResponse)
async def get_amr_dates(
    amr_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Lấy danh sách ngày có dữ liệu cho AMR"""
    try:
        dates = await amr_service.get_available_dates(amr_id)
        
        # Chuyển đổi date objects thành string
        date_strings = [d.isoformat() for d in dates]
        
        return APIResponse(
            success=True,
            message="Danh sách ngày có dữ liệu",
            data=date_strings
        )
        
    except Exception as e:
        logger.error(f"Lỗi lấy danh sách ngày: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/process_daily/{target_date}", response_model=APIResponse)
async def process_daily_data(
    target_date: date,
    api_key: str = Depends(verify_api_key)
):
    """Xử lý dữ liệu cho tất cả AMR trong một ngày"""
    try:
        await data_processor.process_all_amrs_daily(target_date)
        
        return APIResponse(
            success=True,
            message=f"Đã xử lý dữ liệu cho ngày {target_date}"
        )
        
    except Exception as e:
        logger.error(f"Lỗi xử lý dữ liệu hàng loạt: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/health", response_model=APIResponse)
async def health_check():
    """Health check endpoint"""
    return APIResponse(
        success=True,
        message="AMR Analytics API is running"
    ) 