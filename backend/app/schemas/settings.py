from typing import Optional

from pydantic import BaseModel, Field


class SettingItem(BaseModel):
    key: str
    value: str


class SettingsResponse(BaseModel):
    settings: dict[str, str]


class SettingsUpdateRequest(BaseModel):
    settings: dict[str, str]


class ViolationTypeItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class ViolationTypesResponse(BaseModel):
    types: list[str]
