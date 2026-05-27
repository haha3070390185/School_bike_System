from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class VehicleCreateRequest(BaseModel):
    plate_number: str = Field(..., min_length=1, max_length=20, description="车牌号")
    vehicle_type: str = Field(..., description="车型")
    battery_type: str = Field(..., description="电池类型")
    is_lithium: bool = Field(default=False, description="是否锂电池")


class VehicleResponse(BaseModel):
    id: int
    owner_id: str
    plate_number: str
    vehicle_type: str
    battery_type: str
    is_lithium: bool
    photo_url: str
    qr_code_url: str
    qr_code_data: str
    status: str
    reject_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VehicleListResponse(BaseModel):
    vehicles: list[VehicleResponse]
    total: int


class VehiclePaginatedResponse(BaseModel):
    vehicles: list[VehicleResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class VehicleAuditRequest(BaseModel):
    status: str = Field(..., description="审核结果：已通过/已驳回")
    reason: Optional[str] = Field(default=None, description="驳回原因")
