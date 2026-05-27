from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ParkingZoneCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    location: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="")
    capacity: int = Field(default=0, ge=0)
    open_time: str = Field(default="全天开放")
    is_active: bool = Field(default=True)


class ParkingZoneUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    location: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    capacity: Optional[int] = Field(None, ge=0)
    open_time: Optional[str] = None
    is_active: Optional[bool] = None


class ParkingZoneResponse(BaseModel):
    id: int
    name: str
    location: str
    description: str
    capacity: int
    open_time: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ParkingZoneListResponse(BaseModel):
    zones: list[ParkingZoneResponse]
    total: int
