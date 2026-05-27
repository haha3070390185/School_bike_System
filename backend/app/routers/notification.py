from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.notification import Notification, NotificationRead
from app.schemas.notification import (
    NotificationCreateRequest,
    NotificationResponse,
    NotificationPaginatedResponse,
    UnreadCountResponse,
)
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def create_notification(
    request: NotificationCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    notification = Notification(
        title=request.title,
        content=request.content,
        publisher_id=current_user.user_id,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return NotificationResponse(
        id=notification.id,
        title=notification.title,
        content=notification.content,
        publisher_id=notification.publisher_id,
        created_at=notification.created_at,
        is_read=False,
    )


@router.get("/admin/list", response_model=NotificationPaginatedResponse)
def get_notifications_admin(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(Notification)
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    notifications = query.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for n in notifications:
        result.append(NotificationResponse(
            id=n.id,
            title=n.title,
            content=n.content,
            publisher_id=n.publisher_id,
            created_at=n.created_at,
            is_read=True,
        ))

    return NotificationPaginatedResponse(
        notifications=result,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.delete("/admin/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="通知不存在")
    db.query(NotificationRead).filter(NotificationRead.notification_id == notification_id).delete()
    db.delete(notification)
    db.commit()
    return {"detail": "通知已删除"}


@router.get("/list", response_model=NotificationPaginatedResponse)
def get_notifications_user(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Notification)
    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    notifications = query.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    read_ids = set(
        r.notification_id for r in
        db.query(NotificationRead.notification_id)
        .filter(NotificationRead.user_id == current_user.user_id)
        .all()
    )

    result = []
    for n in notifications:
        result.append(NotificationResponse(
            id=n.id,
            title=n.title,
            content=n.content,
            publisher_id=n.publisher_id,
            created_at=n.created_at,
            is_read=n.id in read_ids,
        ))

    return NotificationPaginatedResponse(
        notifications=result,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/unread-count", response_model=UnreadCountResponse)
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_notifications = db.query(Notification).count()
    read_count = db.query(NotificationRead).filter(
        NotificationRead.user_id == current_user.user_id
    ).count()
    return UnreadCountResponse(count=max(0, total_notifications - read_count))


@router.post("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="通知不存在")

    existing = db.query(NotificationRead).filter(
        NotificationRead.notification_id == notification_id,
        NotificationRead.user_id == current_user.user_id,
    ).first()

    if not existing:
        read_record = NotificationRead(
            notification_id=notification_id,
            user_id=current_user.user_id,
        )
        db.add(read_record)
        db.commit()

    return {"detail": "已标记为已读"}
