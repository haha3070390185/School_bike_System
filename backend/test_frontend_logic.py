"""
前端路由逻辑和接口数据流转验证测试
验证：路由配置正确性、API接口路径匹配、组件导入关系
"""
import os
import sys
import re
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FRONTEND_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "src")


def read_file(rel_path):
    full_path = os.path.join(FRONTEND_SRC, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


class TestFrontendRouting:
    """前端路由逻辑测试"""

    def test_router_file_exists(self):
        """路由配置文件存在"""
        assert os.path.exists(os.path.join(FRONTEND_SRC, "router", "index.js"))

    def test_all_admin_routes_defined(self):
        """所有管理端路由已定义"""
        router_content = read_file("router/index.js")
        admin_routes = [
            "/admin",
            "/admin/users",
            "/admin/pending",
            "/admin/approved",
            "/admin/violations",
            "/admin/notifications",
            "/admin/stats",
        ]
        for route in admin_routes:
            assert f"path: '{route}'" in router_content, f"Missing route: {route}"

    def test_all_user_routes_defined(self):
        """所有用户端路由已定义"""
        router_content = read_file("router/index.js")
        user_routes = [
            "/dashboard",
            "/vehicle/register",
            "/vehicles",
            "/notifications",
            "/violations",
        ]
        for route in user_routes:
            assert f"path: '{route}'" in router_content, f"Missing route: {route}"

    def test_admin_routes_require_admin_role(self):
        """管理端路由需要admin角色"""
        router_content = read_file("router/index.js")
        admin_route_blocks = re.findall(r"path: '/admin[^}]+}", router_content, re.DOTALL)
        for block in admin_route_blocks:
            assert "role: 'admin'" in block, f"Admin route missing role check: {block[:50]}"

    def test_user_routes_require_driver_role(self):
        """用户端路由需要driver角色"""
        router_content = read_file("router/index.js")
        driver_routes = ["/dashboard", "/vehicle/register", "/vehicles", "/notifications", "/violations"]
        for route in driver_routes:
            pattern = f"path: '{route}'[^}}]+}}"
            match = re.search(pattern, router_content, re.DOTALL)
            if match:
                assert "role: 'driver'" in match.group(), f"Route {route} missing driver role"

    def test_all_view_files_exist(self):
        """所有路由引用的视图组件文件存在"""
        views_dir = os.path.join(FRONTEND_SRC, "views")
        expected_views = [
            "Login.vue",
            "Dashboard.vue",
            "VehicleRegister.vue",
            "MyVehicles.vue",
            "AdminPanel.vue",
            "UserManagement.vue",
            "PendingReview.vue",
            "ApprovedVehicles.vue",
            "ViolationManagement.vue",
            "NotificationManagement.vue",
            "DataStats.vue",
            "Notifications.vue",
            "MyViolations.vue",
        ]
        for view in expected_views:
            assert os.path.exists(os.path.join(views_dir, view)), f"Missing view: {view}"

    def test_router_lazy_loading(self):
        """路由使用懒加载"""
        router_content = read_file("router/index.js")
        imports = re.findall(r"component: \(\) => import\('([^']+)'\)", router_content)
        assert len(imports) >= 10, "Should have many lazy-loaded routes"


class TestFrontendAPIIntegration:
    """前端API层与后端接口匹配测试"""

    def test_violation_api_paths_match_backend(self):
        """违规API路径与后端一致"""
        api_content = read_file("api/violation.js")
        assert "'/violations'" in api_content  # POST create
        assert "'/violations/admin/list'" in api_content  # GET admin list
        assert "'/violations/my'" in api_content  # GET user list
        assert "/violations/admin/" in api_content  # DELETE

    def test_notification_api_paths_match_backend(self):
        """通知API路径与后端一致"""
        api_content = read_file("api/notification.js")
        assert "'/notifications'" in api_content  # POST create
        assert "'/notifications/admin/list'" in api_content  # GET admin list
        assert "'/notifications/list'" in api_content  # GET user list
        assert "'/notifications/unread-count'" in api_content  # GET unread count
        assert "/notifications/admin/" in api_content  # DELETE
        assert "/read" in api_content  # POST mark read

    def test_stats_api_paths_match_backend(self):
        """统计API路径与后端一致"""
        api_content = read_file("api/stats.js")
        assert "'/stats/overview'" in api_content

    def test_all_api_modules_use_auth_interceptor(self):
        """所有API模块使用auth拦截器"""
        api_files = ["violation.js", "notification.js", "stats.js"]
        for f in api_files:
            content = read_file(f"api/{f}")
            assert "import api from './auth'" in content, f"{f} missing auth import"


class TestFrontendComponentLogic:
    """前端组件逻辑测试"""

    def test_admin_panel_navigates_to_violations(self):
        """管理面板违规处理按钮可跳转"""
        content = read_file("views/AdminPanel.vue")
        assert "$router.push('/admin/violations')" in content

    def test_admin_panel_navigates_to_notifications(self):
        """管理面板通知发布按钮可跳转"""
        content = read_file("views/AdminPanel.vue")
        assert "$router.push('/admin/notifications')" in content

    def test_admin_panel_navigates_to_stats(self):
        """管理面板数据统计按钮可跳转"""
        content = read_file("views/AdminPanel.vue")
        assert "$router.push('/admin/stats')" in content

    def test_dashboard_navigates_to_violations(self):
        """用户仪表盘可跳转到违规记录"""
        content = read_file("views/Dashboard.vue")
        assert "$router.push('/violations')" in content

    def test_dashboard_navigates_to_notifications(self):
        """用户仪表盘可跳转到通知列表"""
        content = read_file("views/Dashboard.vue")
        assert "$router.push('/notifications')" in content

    def test_dashboard_imports_violation_api(self):
        """用户仪表盘导入了违规API"""
        content = read_file("views/Dashboard.vue")
        assert "getMyViolations" in content

    def test_dashboard_imports_notification_api(self):
        """用户仪表盘导入了通知API"""
        content = read_file("views/Dashboard.vue")
        assert "getNotificationsUser" in content
        assert "getUnreadCount" in content
        assert "markAsRead" in content

    def test_violation_management_imports(self):
        """违规管理页导入正确"""
        content = read_file("views/ViolationManagement.vue")
        assert "createViolation" in content
        assert "getViolationsAdmin" in content
        assert "deleteViolation" in content
        assert "getApprovedVehicles" in content  # 搜索已通过车辆

    def test_notification_management_imports(self):
        """通知管理页导入正确"""
        content = read_file("views/NotificationManagement.vue")
        assert "createNotification" in content
        assert "getNotificationsAdmin" in content
        assert "deleteNotification" in content

    def test_data_stats_imports(self):
        """数据统计页导入正确"""
        content = read_file("views/DataStats.vue")
        assert "getOverviewStats" in content

    def test_violation_page_back_to_admin(self):
        """违规页面返回按钮指向管理面板"""
        content = read_file("views/ViolationManagement.vue")
        assert "$router.push('/admin')" in content

    def test_notification_page_back_to_admin(self):
        """通知页面返回按钮指向管理面板"""
        content = read_file("views/NotificationManagement.vue")
        assert "$router.push('/admin')" in content

    def test_stats_page_back_to_admin(self):
        """统计页面返回按钮指向管理面板"""
        content = read_file("views/DataStats.vue")
        assert "$router.push('/admin')" in content

    def test_user_notifications_back_to_dashboard(self):
        """用户通知页返回按钮指向仪表盘"""
        content = read_file("views/Notifications.vue")
        assert "$router.push('/dashboard')" in content

    def test_user_violations_back_to_dashboard(self):
        """用户违规记录页返回按钮指向仪表盘"""
        content = read_file("views/MyViolations.vue")
        assert "$router.push('/dashboard')" in content

    def test_admin_panel_loads_violation_data(self):
        """管理面板加载真实违规数据"""
        content = read_file("views/AdminPanel.vue")
        assert "getViolationsAdmin" in content
        assert "recentViolations" in content
        assert "violationCount" in content


class TestFrontendDataFlow:
    """前端数据流转测试"""

    def test_violation_create_flow(self):
        """违规创建数据流：搜索车辆 → 选择 → 填表 → 提交"""
        content = read_file("views/ViolationManagement.vue")
        # 搜索功能
        assert "searchVehicle" in content
        assert "searchResults" in content
        # 选择车辆
        assert "selectVehicle" in content
        assert "selectedVehicle" in content
        # 表单字段
        assert "violation_type" in content
        assert "severity" in content
        assert "location" in content
        assert "description" in content
        # 提交
        assert "submitViolation" in content
        assert "vehicle_id" in content

    def test_notification_publish_flow(self):
        """通知发布数据流：填写标题和内容 → 提交 → 刷新列表"""
        content = read_file("views/NotificationManagement.vue")
        assert "form" in content
        assert "title" in content
        assert "content" in content
        assert "submitNotification" in content
        assert "loadNotifications" in content

    def test_notification_read_flow(self):
        """通知阅读流：列表展示 → 点击 → 标记已读"""
        content = read_file("views/Notifications.vue")
        assert "openNotification" in content
        assert "markAsRead" in content
        assert "is_read" in content
        assert "selectedNotification" in content

    def test_dashboard_data_loading(self):
        """仪表盘数据加载完整性"""
        content = read_file("views/Dashboard.vue")
        assert "loadData" in content
        assert "vehicleCount" in content
        assert "violationCount" in content
        assert "unreadCount" in content
        assert "notifications" in content
        assert "onMounted(loadData)" in content


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v", "--tb=short"])
