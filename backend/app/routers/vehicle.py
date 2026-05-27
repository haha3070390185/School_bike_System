import csv
import io
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.database import get_db
from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.vehicle import (
    VehicleResponse,
    VehicleListResponse,
    VehiclePaginatedResponse,
    VehicleAuditRequest,
)
from app.services.vehicle import generate_qr_code, save_vehicle_photo
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/register", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
async def register_vehicle(
    plate_number: str = Form(...),
    vehicle_type: str = Form(...),
    battery_type: str = Form(...),
    is_lithium: bool = Form(default=False),
    photo: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Vehicle).filter(Vehicle.plate_number == plate_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该车牌号已被登记",
        )

    photo_url = await save_vehicle_photo(photo)

    vehicle = Vehicle(
        owner_id=current_user.user_id,
        plate_number=plate_number,
        vehicle_type=vehicle_type,
        battery_type=battery_type,
        is_lithium=is_lithium,
        photo_url=photo_url,
        qr_code_url="",
        qr_code_data="",
        status="待审核",
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)

    qr_code_url, qr_code_data = generate_qr_code(vehicle.id, plate_number)
    vehicle.qr_code_url = qr_code_url
    vehicle.qr_code_data = qr_code_data
    db.commit()
    db.refresh(vehicle)

    return vehicle


@router.get("/my", response_model=VehicleListResponse)
def get_my_vehicles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicles = db.query(Vehicle).filter(Vehicle.owner_id == current_user.user_id).all()
    return VehicleListResponse(vehicles=vehicles, total=len(vehicles))


@router.get("/detail/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle_detail(
    vehicle_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="车辆不存在")
    if vehicle.owner_id != current_user.user_id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问")
    return vehicle


@router.get("/admin/all", response_model=VehicleListResponse)
def get_all_vehicles(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    vehicles = db.query(Vehicle).all()
    return VehicleListResponse(vehicles=vehicles, total=len(vehicles))


@router.get("/admin/pending", response_model=VehiclePaginatedResponse)
def get_pending_vehicles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    owner_id: Optional[str] = Query(default=None, description="按学号/工号筛选"),
    start_date: Optional[str] = Query(default=None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(default=None, description="结束日期 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(Vehicle).filter(Vehicle.status == "待审核")

    if owner_id:
        query = query.filter(Vehicle.owner_id.contains(owner_id))

    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(Vehicle.created_at >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="开始日期格式错误，应为 YYYY-MM-DD")

    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            query = query.filter(Vehicle.created_at <= end)
        except ValueError:
            raise HTTPException(status_code=400, detail="结束日期格式错误，应为 YYYY-MM-DD")

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    vehicles = query.order_by(Vehicle.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return VehiclePaginatedResponse(
        vehicles=vehicles,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/admin/approved", response_model=VehiclePaginatedResponse)
def get_approved_vehicles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    keyword: Optional[str] = Query(default=None, description="按车牌号或学号搜索"),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(Vehicle).filter(Vehicle.status == "已通过")

    if keyword:
        query = query.filter(
            (Vehicle.plate_number.contains(keyword)) | (Vehicle.owner_id.contains(keyword))
        )

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    vehicles = query.order_by(Vehicle.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return VehiclePaginatedResponse(
        vehicles=vehicles,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/admin/approved/export")
def export_approved_vehicles(
    keyword: Optional[str] = Query(default=None, description="按车牌号或学号搜索"),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(Vehicle).filter(Vehicle.status == "已通过")

    if keyword:
        query = query.filter(
            (Vehicle.plate_number.contains(keyword)) | (Vehicle.owner_id.contains(keyword))
        )

    vehicles = query.order_by(Vehicle.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["序号", "学号/工号", "车牌号", "车辆类型", "电池类型", "是否锂电池", "登记时间"])

    for idx, v in enumerate(vehicles, 1):
        writer.writerow([
            idx,
            v.owner_id,
            v.plate_number,
            v.vehicle_type,
            v.battery_type,
            "是" if v.is_lithium else "否",
            v.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        ])

    output.seek(0)
    content_bytes = output.getvalue().encode("utf-8-sig")

    return StreamingResponse(
        io.BytesIO(content_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=approved_vehicles.csv"},
    )


@router.put("/admin/{vehicle_id}/audit", response_model=VehicleResponse)
def audit_vehicle(
    vehicle_id: int,
    request: VehicleAuditRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="车辆不存在")
    if request.status not in ("已通过", "已驳回"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的审核状态")
    if request.status == "已驳回" and not request.reason:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="驳回必须填写原因")
    vehicle.status = request.status
    vehicle.reject_reason = request.reason or ""
    db.commit()
    db.refresh(vehicle)
    return vehicle
