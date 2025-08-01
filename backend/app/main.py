import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
from .api.activity_api import router as activity_router
from .api.amr_api import router as amr_router
from .services.database import db_service


# Tạo FastAPI app
app = FastAPI(
    title="AMR Analytics API",
    description="API để nhận và xử lý dữ liệu AMR từ ICS system",
    version="1.0.0"
)
# Include các routers vào app
app.include_router(amr_router)
app.include_router(activity_router)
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
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }
    )

# # Startup event
# @app.on_event("startup")
# async def startup_event():
#     try:
#         await db_service.connect()
#     except Exception as e:
#         sys.exit(1)

# # Shutdown event
# @app.on_event("shutdown")
# async def shutdown_event():
#     await db_service.disconnect()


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
    
    host = os.getenv("API_HOST")
    port = int(os.getenv("API_PORT"))
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True
    )