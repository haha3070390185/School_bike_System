from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ViolationCreateRequest(BaseModel):
    vehicle_id: int = Field(..., description="车辆ID")
    violation_type: str = Field(..., description="违规类型")
    severity: str = Field(..., description="严重程度：一般/严重")
    location: str = Field(..., description="违规地点")
    description: str = Field(default="", description="详细描述")


class ViolationResponse(BaseModel):
    id: int
    vehicle_id: int
    owner_id: str
    violation_type: str
    severity: str
    location: str
    description: str
    plate_number: str
    handler_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ViolationPaginatedResponse(BaseModel):
    violations: list[ViolationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
