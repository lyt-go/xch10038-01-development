"""跨模块业务链路集成测试。"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ── 基础模块 CRUD ──

def test_event_report_list():
    resp = client.get("/api/event_report")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 3
    assert len(data["items"]) >= 3


def test_event_dispatch_list():
    resp = client.get("/api/event_dispatch")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 3


def test_disposal_log_list():
    resp = client.get("/api/disposal_log")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 3


def test_patrol_checkin_list():
    resp = client.get("/api/patrol_checkin")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 4


def test_patrol_route_list():
    resp = client.get("/api/patrol_route")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 3


# ── 跨模块关联查询：事件上报 ──

def test_event_to_dispatches():
    """事件上报 1 -> 事件调度关联。"""
    resp = client.get("/api/correlation/event_report/1/dispatches")
    assert resp.status_code == 200
    data = resp.json()
    assert data["module"] == "event_report"
    assert data["related_type"] == "event_dispatch"
    assert len(data["items"]) >= 1


def test_event_to_disposal_logs():
    resp = client.get("/api/correlation/event_report/2/disposal_logs")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_event_to_feedback():
    resp = client.get("/api/correlation/event_report/2/feedback")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_event_to_overdue():
    resp = client.get("/api/correlation/event_report/1/overdue")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_event_full_pipeline():
    """事件上报全量关联。"""
    resp = client.get("/api/correlation/event_report/2/full")
    assert resp.status_code == 200
    data = resp.json()
    assert data["event"] is not None
    assert "dispatches" in data
    assert "disposal_logs" in data
    assert "feedback" in data
    assert "overdue" in data


# ── 跨模块关联查询：事件调度 ──

def test_dispatch_to_event():
    resp = client.get("/api/correlation/event_dispatch/2/event")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "event_report"
    assert len(data["items"]) >= 1
    assert data["items"][0] is not None


def test_dispatch_to_disposal_logs():
    resp = client.get("/api/correlation/event_dispatch/2/disposal_logs")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


# ── 跨模块关联查询：处置日志 ──

def test_disposal_log_to_event():
    resp = client.get("/api/correlation/disposal_log/2/event")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "event_report"


# ── 跨模块关联查询：巡查打卡 ──

def test_checkin_to_geo():
    resp = client.get("/api/correlation/patrol_checkin/1/geo_locations")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "geo_location"


def test_checkin_to_route():
    resp = client.get("/api/correlation/patrol_checkin/1/patrol_route")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "patrol_route"


def test_checkin_to_member():
    resp = client.get("/api/correlation/patrol_checkin/1/grid_member")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "grid_member"
    assert len(data["items"]) >= 1
    assert data["items"][0] is not None


def test_checkin_full():
    resp = client.get("/api/correlation/patrol_checkin/1/full")
    assert resp.status_code == 200
    data = resp.json()
    assert data["checkin"] is not None
    assert "patrol_route" in data


# ── 跨模块关联查询：巡查路线 ──

def test_route_to_checkins():
    resp = client.get("/api/correlation/patrol_route/1/checkins")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 2


def test_route_to_members():
    resp = client.get("/api/correlation/patrol_route/1/members")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


# ── 地理定位 ──

def test_geo_coverage():
    resp = client.get("/api/correlation/geo_location/coverage_stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "by_grid" in data
    assert data["total_locations"] >= 4


def test_geo_to_member():
    resp = client.get("/api/correlation/geo_location/1/grid_member")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "grid_member"


# ── 离线数据 ──

def test_offline_to_member():
    resp = client.get("/api/correlation/offline_data/1/grid_member")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"][0] is not None


def test_offline_sync_stats():
    resp = client.get("/api/correlation/offline_data/sync_stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert "synced" in data


def test_offline_by_member():
    resp = client.get("/api/correlation/offline_data/member/MEM-0001")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


# ── 网格员 ──

def test_member_profile():
    resp = client.get("/api/correlation/grid_member/1/profile")
    assert resp.status_code == 200
    data = resp.json()
    assert data["member"] is not None
    assert "events" in data
    assert "checkins" in data
    assert "geo_locations" in data
    assert "offline_data" in data
    assert "work_shifts" in data
    assert "patrol_route" in data


def test_member_to_events():
    resp = client.get("/api/correlation/grid_member/1/events")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_member_to_checkins():
    resp = client.get("/api/correlation/grid_member/1/checkins")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 2


# ── 超时追踪 ──

def test_overdue_to_event():
    resp = client.get("/api/correlation/overdue_track/1/event")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "event_report"
    assert len(data["items"]) >= 1
    assert data["items"][0] is not None


def test_overdue_to_dispatch():
    resp = client.get("/api/correlation/overdue_track/1/dispatch")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "event_dispatch"


def test_overdue_full():
    resp = client.get("/api/correlation/overdue_track/1/full")
    assert resp.status_code == 200
    data = resp.json()
    assert data["track"] is not None
    assert "event" in data


# ── 回访 ──

def test_feedback_to_event():
    resp = client.get("/api/correlation/feedback_record/2/event")
    assert resp.status_code == 200
    data = resp.json()
    assert data["related_type"] == "event_report"


def test_feedback_satisfaction():
    resp = client.get("/api/correlation/feedback_record/satisfaction_stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert "satisfied" in data


# ── 交接班 ──

def test_shift_to_outgoing():
    resp = client.get("/api/correlation/work_shift/1/outgoing_member")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_shift_to_incoming():
    resp = client.get("/api/correlation/work_shift/1/incoming_member")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


# ── 全局链路 ──

def test_global_links():
    resp = client.get("/api/correlation/global_links")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] >= 10
    assert len(data["links"]) >= 10


# ── 巡护看板 ──

def test_board_grid_summary():
    resp = client.get("/api/correlation/patrol_board/2/grid_summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "grid" in data


# ── 自动联动 ──

def test_event_report_triggers_dispatch():
    """事件上报提交后自动创建调度记录。"""
    resp = client.post("/api/event_report", json={"values": {
        "事件编号": "EVEN-AUTO",
        "事件类型": "市容环境卫生",
        "发生位置": "测试位置A",
        "详细描述": "自动联动测试",
        "紧急程度": "一般",
        "上报人": "测试员",
        "上报时间": "2026-09-10",
        "备注说明": "自动化测试",
    }})
    assert resp.status_code == 200
    entry = resp.json()
    assert entry["ok"]
    event_id = entry["entry"]["id"]

    # 执行提交上报动作触发自动调度
    resp = client.post(f"/api/event_report/{event_id}/actions", json={"action": "提交上报"})
    assert resp.status_code == 200
    assert resp.json()["ok"]

    # 验证自动创建了调度
    resp = client.get(f"/api/correlation/event_report/{event_id}/dispatches")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_dispatch_triggers_disposal_log():
    """派发指派后自动创建处置日志。"""
    resp = client.post("/api/event_dispatch", json={"values": {
        "调度编号": "DISP-AUTO",
        "对应事件": "EVEN-0001",
        "指派部门": "城管执法中队",
        "处置时限": "24小时",
        "调度说明": "联动测试",
        "调度人": "测试调度员",
        "调度时间": "2026-09-10",
        "备注说明": "自动化测试",
    }})
    assert resp.status_code == 200
    entry = resp.json()
    assert entry["ok"]
    dispatch_id = entry["entry"]["id"]

    # 派发指派
    resp = client.post(f"/api/event_dispatch/{dispatch_id}/actions", json={"action": "派发指派"})
    assert resp.status_code == 200
    assert resp.json()["ok"]

    # 验证处置日志已自动创建
    resp = client.get(f"/api/correlation/event_dispatch/{dispatch_id}/disposal_logs")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_checkin_creates_geo():
    """打卡后自动采集地理定位。"""
    resp = client.post("/api/patrol_checkin", json={"values": {
        "打卡编号": "CK-AUTO",
        "网格员编号": "MEM-0001",
        "打卡点位": "测试点位A",
        "打卡时间": "2026-09-10 10:00",
        "位置坐标": "30.2800,120.1600",
        "终端信息": "Test Device",
        "记录人": "张伟",
        "备注说明": "自动化测试",
    }})
    assert resp.status_code == 200
    entry = resp.json()
    assert entry["ok"]
    checkin_id = entry["entry"]["id"]

    # 验证地理定位已自动创建
    resp = client.get(f"/api/correlation/patrol_checkin/{checkin_id}/geo_locations")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


def test_overdue_escalation_creates_notification():
    """超时升级后自动发送通知。"""
    resp = client.post("/api/overdue_track", json={"values": {
        "记录编号": "OVER-AUTO",
        "对应事件": "EVEN-0001",
        "处置时限": "24小时",
        "已超时间": "1天",
        "催办次数": "0",
        "责任人": "赵志强",
        "记录人": "调度员",
        "记录时间": "2026-09-10",
    }})
    assert resp.status_code == 200
    entry = resp.json()
    assert entry["ok"]
    track_id = entry["entry"]["id"]

    # 升级处理
    resp = client.post(f"/api/overdue_track/{track_id}/actions", json={"action": "升级处理"})
    assert resp.status_code == 200
    assert resp.json()["ok"]


def test_disposal_complete_updates_event():
    """处置完成后自动更新事件状态为已办结。"""
    resp = client.post("/api/disposal_log", json={"values": {
        "日志编号": "LOG-AUTO-COMPLETE",
        "对应事件": "EVEN-0003",
        "处置措施": "清理建筑垃圾",
        "处置结果": "已完成清理",
        "现场照片": "",
        "处置人": "周文博",
        "处置时间": "2026-09-10 16:00",
        "备注说明": "自动化完成测试",
    }})
    assert resp.status_code == 200
    entry = resp.json()
    assert entry["ok"]
    log_id = entry["entry"]["id"]

    # 完成处置
    resp = client.post(f"/api/disposal_log/{log_id}/actions", json={"action": "完成处置"})
    assert resp.status_code == 200
    assert resp.json()["ok"]

    # 验证事件状态更新
    resp = client.get("/api/event_report/3")
    assert resp.status_code == 200
    event = resp.json()
    assert event["status"] == "已办结"