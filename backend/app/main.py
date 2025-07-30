import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import sys

from .api import amr_router
from .services.database import db_service

# Cấu hình logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# Tạo FastAPI app
app = FastAPI(
    title="AMR Analytics API",
    description="API để nhận và xử lý dữ liệu AMR từ ICS system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong production, chỉ định domain cụ thể
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info("Khởi động AMR Analytics API...")
    
    # Kết nối database
    try:
        await db_service.connect()
        logger.info("Kết nối database thành công")
    except Exception as e:
        logger.error(f"Lỗi kết nối database: {e}")
        sys.exit(1)

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Đóng AMR Analytics API...")
    await db_service.disconnect()

# Include routers
app.include_router(amr_router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AMR Analytics API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True
    ) 