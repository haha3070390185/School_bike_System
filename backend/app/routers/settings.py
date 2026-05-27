import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.settings import SystemSettings
from app.schemas.settings import SettingsResponse, SettingsUpdateRequest, ViolationTypesResponse
from app.dependencies import require_role

router = APIRouter()

DEFAULT_SETTINGS = {
    "system_name": "校园电动车管理系统",
    "campus_name": "XX大学",
    "contact_phone": "010-12345678",
    "contact_email": "admin@school.edu.cn",
    "max_vehicles_per_user": "3",
    "speed_limit": "15",
    "teaching_area_speed_limit": "10",
}

DEFAULT_VIOLATION_TYPES = [
    "超速行驶",
    "违规停放",
    "未佩戴头盔",
    "闯红灯",
    "逆行",
    "违规载人",
    "校内飙车",
    "未登记上路",
]


@router.get("", response_model=SettingsResponse)
def get_settings(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    records = db.query(SystemSettings).all()
    settings = {r.key: r.value for r in records}
    for key, value in DEFAULT_SETTINGS.items():
        if key not in settings:
            settings[key] = value
    return SettingsResponse(settings=settings)


@router.put("")
def update_settings(
    request: SettingsUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    for key, value in request.settings.items():
        record = db.query(SystemSettings).filter(SystemSettings.key == key).first()
        if record:
            record.value = value
        else:
            record = SystemSettings(key=key, value=value)
            db.add(record)
    db.commit()
    return {"detail": "设置已更新"}


@router.get("/violation-types", response_model=ViolationTypesResponse)
def get_violation_types(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    record = db.query(SystemSettings).filter(SystemSettings.key == "violation_types").first()
    if record:
        types = json.loads(record.value)
    else:
        types = DEFAULT_VIOLATION_TYPES
    return ViolationTypesResponse(types=types)


@router.put("/violation-types")
def update_violation_types(
    request: ViolationTypesResponse,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    record = db.query(SystemSettings).filter(SystemSettings.key == "violation_types").first()
    if record:
        record.value = json.dumps(request.types, ensure_ascii=False)
    else:
        record = SystemSettings(key="violation_types", value=json.dumps(request.types, ensure_ascii=False))
        db.add(record)
    db.commit()
    return {"detail": "违规类型已更新"}
