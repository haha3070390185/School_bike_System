"""
校园电动车管理系统 - 综合测试套件
覆盖：单元测试 + 集成测试 + 模块兼容性 + 数据流转
"""
import os
import sys
import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.violation import Violation
from app.models.notification import Notification, NotificationRead
from app.services.auth import get_password_hash, create_access_token

# ===== Test Database Setup =====
TEST_DATABASE_URL = "sqlite:///./test_comprehensive.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def get_admin_token():
    return create_access_token({"sub": "admin", "role": "admin"})


def get_user_token(user_id="testuser"):
    return create_access_token({"sub": user_id, "role": "driver"})


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ===== Fixtures =====
@pytest.fixture(autouse=True, scope="module")
def setup_database():
    Base.metadata.create_all(bind=engine)
    db = TestSessionLocal()

    # Create admin
    admin = User(
        user_id="admin",
        username="管理员",
        hashed_password=get_password_hash("admin123"),
        role="admin",
    )
    db.add(admin)

    # Create test users
    user1 = User(
        user_id="testuser",
        username="测试用户",
        nickname="小明",
        hashed_password=get_password_hash("123456"),
        role="driver",
    )
    user2 = User(
        user_id="testuser2",
        username="测试用户2",
        nickname="小红",
        hashed_password=get_password_hash("123456"),
        role="driver",
    )
    db.add_all([user1, user2])

    # Create test vehicles
    v1 = Vehicle(
        owner_id="testuser",
        plate_number="京A12345",
        vehicle_type="电动自行车",
        battery_type="铅酸电池",
        is_lithium=False,
        photo_url="/uploads/test.jpg",
        qr_code_url="/uploads/qr.png",
        qr_code_data="QR_1_京A12345",
        status="已通过",
    )
    v2 = Vehicle(
        owner_id="testuser",
        plate_number="京B67890",
        vehicle_type="电动摩托车",
        battery_type="锂电池",
        is_lithium=True,
        photo_url="/uploads/test2.jpg",
        qr_code_url="/uploads/qr2.png",
        qr_code_data="QR_2_京B67890",
        status="待审核",
    )
    v3 = Vehicle(
        owner_id="testuser2",
        plate_number="京C11111",
        vehicle_type="电动自行车",
        battery_type="铅酸电池",
        is_lithium=False,
        photo_url="/uploads/test3.jpg",
        qr_code_url="/uploads/qr3.png",
        qr_code_data="QR_3_京C11111",
        status="已通过",
    )
    db.add_all([v1, v2, v3])
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=engine)
    if os.path.exists("./test_comprehensive.db"):
        os.remove("./test_comprehensive.db")


# ========================================
# PART 1: 违规处理模块 - 单元测试
# ========================================
class TestViolationUnit:
    """违规处理模块单元测试"""

    def test_create_violation_success(self):
        """测试正常创建违规记录"""
        token = get_admin_token()
        resp = client.post("/api/violations", json={
            "vehicle_id": 1,
            "violation_type": "超速行驶",
            "severity": "严重",
            "location": "教学区",
            "description": "在教学区超速行驶，时速超过30km/h",
        }, headers=auth_header(token))
        assert resp.status_code == 201
        data = resp.json()
        assert data["violation_type"] == "超速行驶"
        assert data["severity"] == "严重"
        assert data["owner_id"] == "testuser"
        assert data["plate_number"] == "京A12345"
        assert data["handler_id"] == "admin"

    def test_create_violation_vehicle_not_approved(self):
        """测试对未通过车辆创建违规 - 应被拒绝"""
        token = get_admin_token()
        resp = client.post("/api/violations", json={
            "vehicle_id": 2,  # 待审核状态
            "violation_type": "违规停放",
            "severity": "一般",
            "location": "宿舍区",
        }, headers=auth_header(token))
        assert resp.status_code == 400
        assert "只能对已通过审核的车辆" in resp.json()["detail"]

    def test_create_violation_invalid_severity(self):
        """测试无效的严重程度"""
        token = get_admin_token()
        resp = client.post("/api/violations", json={
            "vehicle_id": 1,
            "violation_type": "超速",
            "severity": "非常严重",
            "location": "校门口",
        }, headers=auth_header(token))
        assert resp.status_code == 400
        assert "严重程度" in resp.json()["detail"]

    def test_create_violation_vehicle_not_found(self):
        """测试不存在的车辆"""
        token = get_admin_token()
        resp = client.post("/api/violations", json={
            "vehicle_id": 999,
            "violation_type": "违规停放",
            "severity": "一般",
            "location": "图书馆",
        }, headers=auth_header(token))
        assert resp.status_code == 404

    def test_create_violation_unauthorized(self):
        """测试普通用户无法创建违规"""
        token = get_user_token()
        resp = client.post("/api/violations", json={
            "vehicle_id": 1,
            "violation_type": "超速",
            "severity": "一般",
            "location": "校门口",
        }, headers=auth_header(token))
        assert resp.status_code == 403

    def test_get_violations_admin_list(self):
        """测试管理员获取违规列表"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "violations" in data
        assert "total" in data
        assert "page" in data
        assert data["total"] >= 1

    def test_get_violations_admin_filter_severity(self):
        """测试按严重程度筛选"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list?severity=严重", headers=auth_header(token))
        assert resp.status_code == 200
        for v in resp.json()["violations"]:
            assert v["severity"] == "严重"

    def test_get_violations_admin_filter_keyword(self):
        """测试按关键词搜索"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list?keyword=京A12345", headers=auth_header(token))
        assert resp.status_code == 200
        for v in resp.json()["violations"]:
            assert "京A12345" in v["plate_number"] or "京A12345" in v["owner_id"]

    def test_get_my_violations(self):
        """测试用户获取自己的违规记录"""
        token = get_user_token("testuser")
        resp = client.get("/api/violations/my", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        for v in data["violations"]:
            assert v["owner_id"] == "testuser"

    def test_get_my_violations_other_user(self):
        """测试用户只能看到自己的违规"""
        token = get_user_token("testuser2")
        resp = client.get("/api/violations/my", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        for v in data["violations"]:
            assert v["owner_id"] == "testuser2"

    def test_delete_violation(self):
        """测试删除违规记录"""
        token = get_admin_token()
        # 先创建一条
        create_resp = client.post("/api/violations", json={
            "vehicle_id": 1,
            "violation_type": "违规停放",
            "severity": "一般",
            "location": "食堂门口",
        }, headers=auth_header(token))
        vid = create_resp.json()["id"]

        # 删除
        resp = client.delete(f"/api/violations/admin/{vid}", headers=auth_header(token))
        assert resp.status_code == 200
        assert "已删除" in resp.json()["detail"]

    def test_delete_violation_not_found(self):
        """测试删除不存在的违规记录"""
        token = get_admin_token()
        resp = client.delete("/api/violations/admin/9999", headers=auth_header(token))
        assert resp.status_code == 404


# ========================================
# PART 2: 通知发布模块 - 单元测试
# ========================================
class TestNotificationUnit:
    """通知发布模块单元测试"""

    def test_create_notification_success(self):
        """测试正常发布通知"""
        token = get_admin_token()
        resp = client.post("/api/notifications", json={
            "title": "关于加强校园电动车管理的通知",
            "content": "为确保校园安全，即日起加强电动车管理，所有电动车必须完成登记。",
        }, headers=auth_header(token))
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "关于加强校园电动车管理的通知"
        assert data["publisher_id"] == "admin"
        assert data["is_read"] == False

    def test_create_notification_empty_title(self):
        """测试空标题"""
        token = get_admin_token()
        resp = client.post("/api/notifications", json={
            "title": "",
            "content": "内容",
        }, headers=auth_header(token))
        assert resp.status_code == 422

    def test_create_notification_unauthorized(self):
        """测试普通用户无法发布通知"""
        token = get_user_token()
        resp = client.post("/api/notifications", json={
            "title": "测试",
            "content": "内容",
        }, headers=auth_header(token))
        assert resp.status_code == 403

    def test_get_notifications_admin(self):
        """测试管理员获取通知列表"""
        token = get_admin_token()
        resp = client.get("/api/notifications/admin/list", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "notifications" in data
        assert data["total"] >= 1

    def test_get_notifications_user(self):
        """测试用户获取通知列表"""
        token = get_user_token()
        resp = client.get("/api/notifications/list", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "notifications" in data
        assert data["total"] >= 1
        for n in data["notifications"]:
            assert "is_read" in n

    def test_get_unread_count(self):
        """测试获取未读计数"""
        token = get_user_token()
        resp = client.get("/api/notifications/unread-count", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "count" in data
        assert data["count"] >= 1

    def test_mark_as_read(self):
        """测试标记已读"""
        token = get_user_token()
        # 获取通知列表
        list_resp = client.get("/api/notifications/list", headers=auth_header(token))
        notif_id = list_resp.json()["notifications"][0]["id"]

        # 标记已读
        resp = client.post(f"/api/notifications/{notif_id}/read", headers=auth_header(token))
        assert resp.status_code == 200

        # 再次获取，验证已读状态
        list_resp2 = client.get("/api/notifications/list", headers=auth_header(token))
        for n in list_resp2.json()["notifications"]:
            if n["id"] == notif_id:
                assert n["is_read"] == True

    def test_mark_as_read_idempotent(self):
        """测试重复标记已读不报错"""
        token = get_user_token()
        list_resp = client.get("/api/notifications/list", headers=auth_header(token))
        notif_id = list_resp.json()["notifications"][0]["id"]

        resp1 = client.post(f"/api/notifications/{notif_id}/read", headers=auth_header(token))
        resp2 = client.post(f"/api/notifications/{notif_id}/read", headers=auth_header(token))
        assert resp1.status_code == 200
        assert resp2.status_code == 200

    def test_mark_as_read_not_found(self):
        """测试标记不存在的通知"""
        token = get_user_token()
        resp = client.post("/api/notifications/9999/read", headers=auth_header(token))
        assert resp.status_code == 404

    def test_unread_count_decreases_after_read(self):
        """测试已读后未读数减少"""
        token = get_user_token("testuser2")
        # 获取初始未读数
        count_resp1 = client.get("/api/notifications/unread-count", headers=auth_header(token))
        initial_count = count_resp1.json()["count"]

        # 标记一条已读
        list_resp = client.get("/api/notifications/list", headers=auth_header(token))
        notifs = [n for n in list_resp.json()["notifications"] if not n["is_read"]]
        if notifs:
            client.post(f"/api/notifications/{notifs[0]['id']}/read", headers=auth_header(token))
            count_resp2 = client.get("/api/notifications/unread-count", headers=auth_header(token))
            assert count_resp2.json()["count"] == initial_count - 1

    def test_delete_notification(self):
        """测试删除通知"""
        token = get_admin_token()
        # 先发布一条
        create_resp = client.post("/api/notifications", json={
            "title": "临时通知-待删除",
            "content": "这条会被删除",
        }, headers=auth_header(token))
        nid = create_resp.json()["id"]

        # 删除
        resp = client.delete(f"/api/notifications/admin/{nid}", headers=auth_header(token))
        assert resp.status_code == 200

    def test_delete_notification_not_found(self):
        """测试删除不存在的通知"""
        token = get_admin_token()
        resp = client.delete("/api/notifications/admin/9999", headers=auth_header(token))
        assert resp.status_code == 404


# ========================================
# PART 3: 数据统计模块 - 单元测试
# ========================================
class TestStatsUnit:
    """数据统计模块单元测试"""

    def test_get_overview_stats(self):
        """测试获取统计概览"""
        token = get_admin_token()
        resp = client.get("/api/stats/overview", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()

        # 验证数据结构
        assert "users" in data
        assert "vehicles" in data
        assert "violations" in data

        # 用户统计
        assert "total" in data["users"]
        assert "new_this_week" in data["users"]
        assert data["users"]["total"] >= 2  # testuser + testuser2

        # 车辆统计
        assert "total" in data["vehicles"]
        assert "approved" in data["vehicles"]
        assert "pending" in data["vehicles"]
        assert "rejected" in data["vehicles"]
        assert "types" in data["vehicles"]
        assert "lithium" in data["vehicles"]
        assert "non_lithium" in data["vehicles"]
        assert "monthly_registrations" in data["vehicles"]
        assert data["vehicles"]["total"] >= 3
        assert data["vehicles"]["approved"] >= 2
        assert data["vehicles"]["pending"] >= 1

        # 违规统计
        assert "total" in data["violations"]
        assert "this_month" in data["violations"]
        assert "types" in data["violations"]
        assert "severity" in data["violations"]
        assert "monthly_trend" in data["violations"]

    def test_stats_monthly_trend_format(self):
        """测试月度趋势数据格式"""
        token = get_admin_token()
        resp = client.get("/api/stats/overview", headers=auth_header(token))
        data = resp.json()

        # 近6月趋势应有6条数据
        assert len(data["violations"]["monthly_trend"]) == 6
        assert len(data["vehicles"]["monthly_registrations"]) == 6

        for item in data["violations"]["monthly_trend"]:
            assert "month" in item
            assert "count" in item
            assert len(item["month"]) == 7  # YYYY-MM format

    def test_stats_vehicle_types(self):
        """测试车辆类型统计"""
        token = get_admin_token()
        resp = client.get("/api/stats/overview", headers=auth_header(token))
        data = resp.json()
        types = data["vehicles"]["types"]
        assert len(types) >= 1
        total_from_types = sum(t["count"] for t in types)
        assert total_from_types == data["vehicles"]["total"]

    def test_stats_unauthorized(self):
        """测试普通用户无法获取统计"""
        token = get_user_token()
        resp = client.get("/api/stats/overview", headers=auth_header(token))
        assert resp.status_code == 403


# ========================================
# PART 4: 模块间集成测试
# ========================================
class TestIntegration:
    """模块间集成测试 - 验证数据流转和模块协作"""

    def test_violation_reflects_in_stats(self):
        """测试违规创建后统计数据更新"""
        token = get_admin_token()

        # 获取当前统计
        stats_before = client.get("/api/stats/overview", headers=auth_header(token)).json()
        violation_count_before = stats_before["violations"]["total"]

        # 创建违规
        client.post("/api/violations", json={
            "vehicle_id": 3,
            "violation_type": "闯红灯",
            "severity": "严重",
            "location": "校门口",
            "description": "闯红灯通过十字路口",
        }, headers=auth_header(token))

        # 验证统计更新
        stats_after = client.get("/api/stats/overview", headers=auth_header(token)).json()
        assert stats_after["violations"]["total"] == violation_count_before + 1

    def test_notification_flow_admin_to_user(self):
        """测试通知从发布到用户接收的完整流程"""
        admin_token = get_admin_token()
        user_token = get_user_token("testuser2")

        # 管理员发布通知
        create_resp = client.post("/api/notifications", json={
            "title": "紧急通知：暴雨预警",
            "content": "今日下午有强降雨，请注意电动车停放安全。",
        }, headers=auth_header(admin_token))
        assert create_resp.status_code == 201
        notif_id = create_resp.json()["id"]

        # 用户端能看到
        user_list = client.get("/api/notifications/list", headers=auth_header(user_token)).json()
        ids = [n["id"] for n in user_list["notifications"]]
        assert notif_id in ids

        # 未读计数增加
        unread = client.get("/api/notifications/unread-count", headers=auth_header(user_token)).json()
        assert unread["count"] >= 1

        # 用户标记已读
        client.post(f"/api/notifications/{notif_id}/read", headers=auth_header(user_token))

        # 验证已读状态
        user_list2 = client.get("/api/notifications/list", headers=auth_header(user_token)).json()
        for n in user_list2["notifications"]:
            if n["id"] == notif_id:
                assert n["is_read"] == True

    def test_violation_and_user_vehicle_isolation(self):
        """测试违规记录的用户隔离性"""
        admin_token = get_admin_token()
        user1_token = get_user_token("testuser")
        user2_token = get_user_token("testuser2")

        # 对user2的车辆创建违规
        client.post("/api/violations", json={
            "vehicle_id": 3,  # testuser2的车
            "violation_type": "载人行驶",
            "severity": "一般",
            "location": "宿舍区",
        }, headers=auth_header(admin_token))

        # user1看不到user2的违规
        user1_violations = client.get("/api/violations/my", headers=auth_header(user1_token)).json()
        for v in user1_violations["violations"]:
            assert v["owner_id"] == "testuser"

        # user2能看到自己的违规
        user2_violations = client.get("/api/violations/my", headers=auth_header(user2_token)).json()
        has_violation = any(v["violation_type"] == "载人行驶" for v in user2_violations["violations"])
        assert has_violation

    def test_notification_read_status_user_isolation(self):
        """测试通知已读状态的用户隔离性"""
        admin_token = get_admin_token()
        user1_token = get_user_token("testuser")
        user2_token = get_user_token("testuser2")

        # 发布通知
        resp = client.post("/api/notifications", json={
            "title": "隔离性测试通知",
            "content": "测试内容",
        }, headers=auth_header(admin_token))
        nid = resp.json()["id"]

        # user1标记已读
        client.post(f"/api/notifications/{nid}/read", headers=auth_header(user1_token))

        # user1已读
        list1 = client.get("/api/notifications/list", headers=auth_header(user1_token)).json()
        for n in list1["notifications"]:
            if n["id"] == nid:
                assert n["is_read"] == True

        # user2仍未读
        list2 = client.get("/api/notifications/list", headers=auth_header(user2_token)).json()
        for n in list2["notifications"]:
            if n["id"] == nid:
                assert n["is_read"] == False

    def test_vehicle_status_affects_violation_creation(self):
        """测试车辆审核状态与违规创建的联动"""
        admin_token = get_admin_token()

        # 待审核车辆不能被违规处理
        resp = client.post("/api/violations", json={
            "vehicle_id": 2,  # 待审核
            "violation_type": "超速",
            "severity": "一般",
            "location": "校内",
        }, headers=auth_header(admin_token))
        assert resp.status_code == 400

        # 审核通过
        client.put("/api/vehicles/admin/2/audit", json={
            "status": "已通过",
        }, headers=auth_header(admin_token))

        # 通过后可以创建违规
        resp2 = client.post("/api/violations", json={
            "vehicle_id": 2,
            "violation_type": "逆行",
            "severity": "严重",
            "location": "校门口",
        }, headers=auth_header(admin_token))
        assert resp2.status_code == 201

    def test_delete_notification_clears_read_records(self):
        """测试删除通知时清理已读记录"""
        admin_token = get_admin_token()
        user_token = get_user_token()

        # 发布通知
        resp = client.post("/api/notifications", json={
            "title": "待删除通知",
            "content": "内容",
        }, headers=auth_header(admin_token))
        nid = resp.json()["id"]

        # 用户标记已读
        client.post(f"/api/notifications/{nid}/read", headers=auth_header(user_token))

        # 删除通知
        del_resp = client.delete(f"/api/notifications/admin/{nid}", headers=auth_header(admin_token))
        assert del_resp.status_code == 200

        # 通知列表中不再出现
        list_resp = client.get("/api/notifications/list", headers=auth_header(user_token)).json()
        ids = [n["id"] for n in list_resp["notifications"]]
        assert nid not in ids

    def test_stats_consistency_with_vehicle_data(self):
        """测试统计数据与车辆实际数据的一致性"""
        admin_token = get_admin_token()

        stats = client.get("/api/stats/overview", headers=auth_header(admin_token)).json()
        all_vehicles = client.get("/api/vehicles/admin/all", headers=auth_header(admin_token)).json()

        # 统计的总数应该一致
        assert stats["vehicles"]["total"] == all_vehicles["total"]

        # 各状态之和等于总数
        assert (stats["vehicles"]["approved"] + stats["vehicles"]["pending"] + stats["vehicles"]["rejected"]) == stats["vehicles"]["total"]

        # 锂电池 + 非锂电池 = 总数
        assert (stats["vehicles"]["lithium"] + stats["vehicles"]["non_lithium"]) == stats["vehicles"]["total"]


# ========================================
# PART 5: 认证与权限边界测试
# ========================================
class TestAuthBoundary:
    """认证和权限边界测试"""

    def test_no_token_violations(self):
        """无token访问违规接口"""
        resp = client.get("/api/violations/admin/list")
        assert resp.status_code == 401

    def test_no_token_notifications(self):
        """无token访问通知接口"""
        resp = client.get("/api/notifications/list")
        assert resp.status_code == 401

    def test_no_token_stats(self):
        """无token访问统计接口"""
        resp = client.get("/api/stats/overview")
        assert resp.status_code == 401

    def test_user_cannot_access_admin_violations(self):
        """普通用户不能访问管理员违规列表"""
        token = get_user_token()
        resp = client.get("/api/violations/admin/list", headers=auth_header(token))
        assert resp.status_code == 403

    def test_user_cannot_delete_violation(self):
        """普通用户不能删除违规"""
        token = get_user_token()
        resp = client.delete("/api/violations/admin/1", headers=auth_header(token))
        assert resp.status_code == 403

    def test_user_cannot_access_admin_notifications(self):
        """普通用户不能访问管理员通知列表"""
        token = get_user_token()
        resp = client.get("/api/notifications/admin/list", headers=auth_header(token))
        assert resp.status_code == 403

    def test_user_cannot_delete_notification(self):
        """普通用户不能删除通知"""
        token = get_user_token()
        resp = client.delete("/api/notifications/admin/1", headers=auth_header(token))
        assert resp.status_code == 403


# ========================================
# PART 6: 分页与边界值测试
# ========================================
class TestPagination:
    """分页功能测试"""

    def test_violations_pagination(self):
        """测试违规列表分页"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list?page=1&page_size=2", headers=auth_header(token))
        data = resp.json()
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["violations"]) <= 2

    def test_notifications_pagination(self):
        """测试通知列表分页"""
        token = get_admin_token()
        resp = client.get("/api/notifications/admin/list?page=1&page_size=2", headers=auth_header(token))
        data = resp.json()
        assert data["page"] == 1
        assert len(data["notifications"]) <= 2

    def test_violations_page_out_of_range(self):
        """测试超出范围的页码"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list?page=999", headers=auth_header(token))
        assert resp.status_code == 200
        assert resp.json()["violations"] == []

    def test_invalid_page_size(self):
        """测试无效的page_size"""
        token = get_admin_token()
        resp = client.get("/api/violations/admin/list?page_size=0", headers=auth_header(token))
        assert resp.status_code == 422


# ========================================
# PART 7: 原有功能兼容性测试
# ========================================
class TestExistingModuleCompatibility:
    """原有模块兼容性测试 - 确认新增功能不影响原有功能"""

    def test_login_still_works(self):
        """测试登录功能正常"""
        resp = client.post("/api/auth/login", json={
            "user_id": "admin",
            "password": "admin123",
        })
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_user_info_still_works(self):
        """测试获取用户信息正常"""
        token = get_admin_token()
        resp = client.get("/api/auth/me", headers=auth_header(token))
        assert resp.status_code == 200
        assert resp.json()["user_id"] == "admin"

    def test_vehicle_list_still_works(self):
        """测试车辆列表正常"""
        token = get_user_token()
        resp = client.get("/api/vehicles/my", headers=auth_header(token))
        assert resp.status_code == 200

    def test_pending_vehicles_still_works(self):
        """测试待审核列表正常"""
        token = get_admin_token()
        resp = client.get("/api/vehicles/admin/pending", headers=auth_header(token))
        assert resp.status_code == 200

    def test_approved_vehicles_still_works(self):
        """测试已通过列表正常"""
        token = get_admin_token()
        resp = client.get("/api/vehicles/admin/approved", headers=auth_header(token))
        assert resp.status_code == 200

    def test_user_management_still_works(self):
        """测试用户管理正常"""
        token = get_admin_token()
        resp = client.get("/api/auth/admin/users", headers=auth_header(token))
        assert resp.status_code == 200

    def test_vehicle_audit_still_works(self):
        """测试车辆审核功能正常"""
        token = get_admin_token()
        # 不实际修改状态，只验证接口可达
        resp = client.get("/api/vehicles/admin/all", headers=auth_header(token))
        assert resp.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
