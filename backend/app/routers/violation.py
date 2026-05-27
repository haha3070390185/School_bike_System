from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.violation import Violation
from app.schemas.violation import (
    ViolationCreateRequest,
    ViolationResponse,
    ViolationPaginatedResponse,
)
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("", response_model=ViolationResponse, status_code=status.HTTP_201_CREATED)
def create_violation(
    request: ViolationCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    vehicle = db.query(Vehicle).filter(Vehicle.id == request.vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="车辆不存在")
    if vehicle.status != "已通过":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只能对已通过审核的车辆进行违规处理")
    if request.severity not in ("一般", "严重"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="严重程度必须为：一般 或 严重")

    violation = Violation(
        vehicle_id=vehicle.id,
        owner_id=vehicle.owner_id,
        violation_type=request.violation_type,
        severity=request.severity,
        location=request.location,
        description=request.description,
        plate_number=vehicle.plate_number,
        handler_id=current_user.user_id,
    )
    db.add(violation)
    db.commit()
    db.refresh(violation)
    return violation


@router.get("/admin/list", response_model=ViolationPaginatedResponse)
def get_violations_admin(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    keyword: Optional[str] = Query(default=None, description="按车牌号或学号搜索"),
    severity: Optional[str] = Query(default=None, description="按严重程度筛选"),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(Violation)

    if keyword:
        query = query.filter(
            (Violation.plate_number.contains(keyword)) | (Violation.owner_id.contains(keyword))
        )
    if severity:
        query = query.filter(Violation.severity == severity)

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    violations = query.order_by(Violation.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return ViolationPaginatedResponse(
        violations=violations,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/my", response_model=ViolationPaginatedResponse)
def get_my_violations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Violation).filter(Violation.owner_id == current_user.user_id)

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    violations = query.order_by(Violation.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return ViolationPaginatedResponse(
        violations=violations,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.delete("/admin/{violation_id}")
def delete_violation(
    violation_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="违规记录不存在")
    db.delete(violation)
    db.commit()
    return {"detail": "违规记录已删除"}
