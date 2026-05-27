from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.database import engine, Base, SessionLocal
from app.routers import auth, vehicle, violation, notification, stats, parking, settings
from app.config import DEFAULT_ADMIN_ID, DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_NAME
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.violation import Violation
from app.models.notification import Notification, NotificationRead
from app.models.parking import ParkingZone
from app.models.settings import SystemSettings
from app.services.auth import get_password_hash

app = FastAPI(title="校园电动车管理系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(vehicle.router, prefix="/api/vehicles", tags=["车辆管理"])
app.include_router(violation.router, prefix="/api/violations", tags=["违规处理"])
app.include_router(notification.router, prefix="/api/notifications", tags=["通知管理"])
app.include_router(stats.router, prefix="/api/stats", tags=["数据统计"])
app.include_router(parking.router, prefix="/api/parking", tags=["停放区域"])
app.include_router(settings.router, prefix="/api/settings", tags=["系统设置"])

uploads_path = Path("uploads")
uploads_path.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.user_id == DEFAULT_ADMIN_ID).first()
        if not admin:
            admin = User(
                user_id=DEFAULT_ADMIN_ID,
                username=DEFAULT_ADMIN_NAME,
                hashed_password=get_password_hash(DEFAULT_ADMIN_PASSWORD),
                role="admin",
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()
