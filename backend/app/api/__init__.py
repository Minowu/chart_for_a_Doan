from .amr_api import router as amr_router
from .activity_api import router as activity_router

# Export routers để sử dụng trong main.py
__all__ = ["amr_router", "activity_router"]
