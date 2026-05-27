from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NotificationCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="通知标题")
    content: str = Field(..., min_length=1, description="通知内容")


class NotificationResponse(BaseModel):
    id: int
    title: str
    content: str
    publisher_id: str
    created_at: datetime
    is_read: bool = False

    model_config = {"from_attributes": True}


class NotificationPaginatedResponse(BaseModel):
    notifications: list[NotificationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UnreadCountResponse(BaseModel):
    count: int
