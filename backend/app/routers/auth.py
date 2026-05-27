from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
import io

from app.database import get_db
from app.models.user import User
from app.schemas.user import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    RefreshRequest,
    UserResponse,
    UserUpdateRequest,
    UserPaginatedResponse,
    UserImportResult,
)
from app.services.auth import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
)
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, request.user_id, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="学号/工号或密码错误",
        )
    token_data = {"sub": user.user_id, "role": user.role}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(request.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌",
        )
    user_id = payload.get("sub")
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用",
        )
    token_data = {"sub": user.user_id, "role": user.role}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    existing = db.query(User).filter(User.user_id == request.user_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该学号/工号已被注册",
        )
    user = User(
        user_id=request.user_id,
        username=request.username,
        nickname=request.nickname,
        hashed_password=get_password_hash(request.password),
        role=request.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/admin/users", response_model=UserPaginatedResponse)
def get_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    keyword: Optional[str] = Query(default=None, description="按学号/工号或姓名搜索"),
    role: Optional[str] = Query(default=None, description="按角色筛选"),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    query = db.query(User)

    if keyword:
        query = query.filter(
            (User.user_id.contains(keyword)) | (User.username.contains(keyword))
        )
    if role:
        query = query.filter(User.role == role)

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return UserPaginatedResponse(
        users=users,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.put("/admin/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    request: UserUpdateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    if request.username is not None:
        user.username = request.username
    if request.nickname is not None:
        user.nickname = request.nickname
    if request.password is not None:
        user.hashed_password = get_password_hash(request.password)
    if request.role is not None:
        if request.role not in ("admin", "driver"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的角色")
        user.role = request.role
    if request.is_active is not None:
        user.is_active = request.is_active

    db.commit()
    db.refresh(user)
    return user


@router.delete("/admin/users/{user_id}")
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    if user.user_id == current_user.user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除自己的账号")

    db.delete(user)
    db.commit()
    return {"detail": "用户已删除"}


@router.post("/admin/users/import", response_model=UserImportResult)
async def import_users(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="仅支持 .xlsx 或 .xls 格式的文件")

    try:
        import openpyxl
        contents = await file.read()
        wb = openpyxl.load_workbook(io.BytesIO(contents), read_only=True)
        ws = wb.active
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件解析失败，请确认文件格式正确")

    rows = list(ws.iter_rows(min_row=2, values_only=True))
    total_count = len(rows)
    success_count = 0
    errors = []

    for idx, row in enumerate(rows, start=2):
        if not row or len(row) < 2:
            errors.append(f"第{idx}行：数据不完整，至少需要学号和姓名")
            continue

        raw_user_id = row[0]
        raw_username = row[1]
        raw_nickname = row[2] if len(row) > 2 else None
        raw_password = row[3] if len(row) > 3 else None

        if not raw_user_id or not raw_username:
            errors.append(f"第{idx}行：学号或姓名为空")
            continue

        uid = str(raw_user_id).strip()
        uname = str(raw_username).strip()
        nickname = str(raw_nickname).strip() if raw_nickname else None
        password = str(raw_password).strip() if raw_password else uid

        existing = db.query(User).filter(User.user_id == uid).first()
        if existing:
            errors.append(f"第{idx}行：学号 {uid} 已存在")
            continue

        user = User(
            user_id=uid,
            username=uname,
            nickname=nickname,
            hashed_password=get_password_hash(password),
            role="driver",
        )
        db.add(user)
        success_count += 1

    if success_count > 0:
        db.commit()

    return UserImportResult(
        total=total_count,
        success=success_count,
        failed=total_count - success_count,
        errors=errors[:50],
    )
