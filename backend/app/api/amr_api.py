from fastapi import APIRouter, HTTPException
from typing import Optional, List
from datetime import date
from ..models.amr_data import AMRData, AMRDataResponse
from ..services.amr_service import amr_service

router = APIRouter(prefix="/api", tags=["AMR"])

@router.post("/amr_data", response_model=AMRDataResponse)
async def receive_amr_data(amr_data: AMRData):
    """Nhận dữ liệu từ ICS system"""
    try:
        # Lưu dữ liệu vào MongoDB
        success = await amr_service.save_amr_data(amr_data)
        
        if success:
            return AMRDataResponse(
                code=1000,
                desc="success" 
            )
        else:
            return AMRDataResponse(
                code=500,
                desc="failed to save data, possibly duplicate" 
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/amr_list")
async def get_amr_list():
    """Lấy danh sách tất cả AMR"""
    try:
        amr_list = await amr_service.get_amr_list()
        
        return {
            "success":True,
            "message":"Danh sách AMR",
            "data":amr_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "success": True,
        "message": "AMR Analytics API is running"
    }
    