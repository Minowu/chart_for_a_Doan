from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any

class APIResponse(BaseModel):
    """Model chung cho API response"""
    success: bool
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    error_code: Optional[str] = None 