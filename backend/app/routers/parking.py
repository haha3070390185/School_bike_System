from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.parking import ParkingZone
from app.schemas.parking import (
    ParkingZoneCreateRequest,
    ParkingZoneUpdateRequest,
    ParkingZoneResponse,
    ParkingZoneListResponse,
)
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.get("/list", response_model=ParkingZoneListResponse)
def get_parking_zones(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    zones = db.query(ParkingZone).order_by(ParkingZone.created_at.desc()).all()
    return ParkingZoneListResponse(
        zones=[ParkingZoneResponse.model_validate(z) for z in zones],
        total=len(zones),
    )


@router.post("", response_model=ParkingZoneResponse, status_code=status.HTTP_201_CREATED)
def create_parking_zone(
    request: ParkingZoneCreateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    zone = ParkingZone(
        name=request.name,
        location=request.location,
        description=request.description,
        capacity=request.capacity,
        open_time=request.open_time,
        is_active=request.is_active,
    )
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return ParkingZoneResponse.model_validate(zone)


@router.put("/{zone_id}", response_model=ParkingZoneResponse)
def update_parking_zone(
    zone_id: int,
    request: ParkingZoneUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    zone = db.query(ParkingZone).filter(ParkingZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="停放区域不存在")
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(zone, key, value)
    db.commit()
    db.refresh(zone)
    return ParkingZoneResponse.model_validate(zone)


@router.delete("/{zone_id}")
def delete_parking_zone(
    zone_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    zone = db.query(ParkingZone).filter(ParkingZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="停放区域不存在")
    db.delete(zone)
    db.commit()
    return {"detail": "停放区域已删除"}
