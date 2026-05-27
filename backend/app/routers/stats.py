from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.database import get_db
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.violation import Violation
from app.dependencies import require_role

router = APIRouter()


@router.get("/overview")
def get_overview_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    now = datetime.utcnow()
    this_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    this_week_start = now - timedelta(days=now.weekday())
    this_week_start = this_week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    total_users = db.query(User).filter(User.role == "driver").count()
    new_users_this_week = db.query(User).filter(
        User.role == "driver", User.created_at >= this_week_start
    ).count()

    total_vehicles = db.query(Vehicle).count()
    approved_vehicles = db.query(Vehicle).filter(Vehicle.status == "已通过").count()
    pending_vehicles = db.query(Vehicle).filter(Vehicle.status == "待审核").count()
    rejected_vehicles = db.query(Vehicle).filter(Vehicle.status == "已驳回").count()

    total_violations = db.query(Violation).count()
    violations_this_month = db.query(Violation).filter(
        Violation.created_at >= this_month_start
    ).count()

    vehicle_types = db.query(
        Vehicle.vehicle_type, func.count(Vehicle.id)
    ).group_by(Vehicle.vehicle_type).all()

    lithium_count = db.query(Vehicle).filter(Vehicle.is_lithium == True).count()
    non_lithium_count = total_vehicles - lithium_count

    violation_types = db.query(
        Violation.violation_type, func.count(Violation.id)
    ).group_by(Violation.violation_type).all()

    severity_stats = db.query(
        Violation.severity, func.count(Violation.id)
    ).group_by(Violation.severity).all()

    monthly_violations = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timedelta(days=i * 30)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)
        count = db.query(Violation).filter(
            Violation.created_at >= month_start,
            Violation.created_at < month_end,
        ).count()
        monthly_violations.append({
            "month": month_start.strftime("%Y-%m"),
            "count": count,
        })

    monthly_registrations = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timedelta(days=i * 30)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)
        count = db.query(Vehicle).filter(
            Vehicle.created_at >= month_start,
            Vehicle.created_at < month_end,
        ).count()
        monthly_registrations.append({
            "month": month_start.strftime("%Y-%m"),
            "count": count,
        })

    return {
        "users": {
            "total": total_users,
            "new_this_week": new_users_this_week,
        },
        "vehicles": {
            "total": total_vehicles,
            "approved": approved_vehicles,
            "pending": pending_vehicles,
            "rejected": rejected_vehicles,
            "types": [{"name": t[0], "count": t[1]} for t in vehicle_types],
            "lithium": lithium_count,
            "non_lithium": non_lithium_count,
            "monthly_registrations": monthly_registrations,
        },
        "violations": {
            "total": total_violations,
            "this_month": violations_this_month,
            "types": [{"name": t[0], "count": t[1]} for t in violation_types],
            "severity": [{"name": s[0], "count": s[1]} for s in severity_stats],
            "monthly_trend": monthly_violations,
        },
    }
