"""跨模块关联查询 API：查询模块间的跨业务数据链路。"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.services import service_for

router = APIRouter(prefix="/api/correlation", tags=["跨模块关联"])


def require_service(module: str):
    service = service_for(module)
    if service is None:
        raise HTTPException(status_code=404, detail=f"未知业务模块：{module}")
    return service


# ── 事件上报 -> 调度 ──
@router.get("/event_report/{event_id}/dispatches")
def event_to_dispatches(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_dispatches(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "event_dispatch", "items": related}


@router.get("/event_report/{event_id}/disposal_logs")
def event_to_disposal_logs(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_disposal_logs(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "disposal_log", "items": related}


@router.get("/event_report/{event_id}/feedback")
def event_to_feedback(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_feedback(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "feedback_record", "items": related}


@router.get("/event_report/{event_id}/overdue")
def event_to_overdue(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_overdue(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "overdue_track", "items": related}


@router.get("/event_report/{event_id}/photos")
def event_to_photos(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_photos(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "photo_upload", "items": related}


@router.get("/event_report/{event_id}/urgency")
def event_to_urgency(event_id: int):
    svc = require_service("event_report")
    related = svc.get_related_urgency_eval(event_id)
    return {"module": "event_report", "id": event_id, "related_type": "urgency_eval", "items": related}


# ── 事件上报全量关联 ──
@router.get("/event_report/{event_id}/full")
def event_full_pipeline(event_id: int):
    svc = require_service("event_report")
    return {
        "event": svc.get_entry(event_id),
        "dispatches": svc.get_related_dispatches(event_id),
        "disposal_logs": svc.get_related_disposal_logs(event_id),
        "feedback": svc.get_related_feedback(event_id),
        "overdue": svc.get_related_overdue(event_id),
        "photos": svc.get_related_photos(event_id),
        "urgency_evals": svc.get_related_urgency_eval(event_id),
    }


# ── 事件调度 -> 处置日志 / 回访 / 事件 ──
@router.get("/event_dispatch/{dispatch_id}/disposal_logs")
def dispatch_to_disposal_logs(dispatch_id: int):
    svc = require_service("event_dispatch")
    related = svc.get_related_disposal_logs(dispatch_id)
    return {"module": "event_dispatch", "id": dispatch_id, "related_type": "disposal_log", "items": related}


@router.get("/event_dispatch/{dispatch_id}/feedback")
def dispatch_to_feedback(dispatch_id: int):
    svc = require_service("event_dispatch")
    related = svc.get_related_feedback(dispatch_id)
    return {"module": "event_dispatch", "id": dispatch_id, "related_type": "feedback_record", "items": related}


@router.get("/event_dispatch/{dispatch_id}/event")
def dispatch_to_event(dispatch_id: int):
    svc = require_service("event_dispatch")
    related = svc.get_related_event(dispatch_id)
    return {"module": "event_dispatch", "id": dispatch_id, "related_type": "event_report", "items": [related] if related else []}


# ── 处置日志 -> 事件 / 调度 ──
@router.get("/disposal_log/{log_id}/event")
def dispoal_log_to_event(log_id: int):
    svc = require_service("disposal_log")
    related = svc.get_related_event(log_id)
    return {"module": "disposal_log", "id": log_id, "related_type": "event_report", "items": [related] if related else []}


@router.get("/disposal_log/{log_id}/dispatch")
def dispoal_log_to_dispatch(log_id: int):
    svc = require_service("disposal_log")
    related = svc.get_related_dispatch(log_id)
    return {"module": "disposal_log", "id": log_id, "related_type": "event_dispatch", "items": [related] if related else []}


# ── 巡查打卡 -> 地理定位 / 路线 / 网格员 ──
@router.get("/patrol_checkin/{checkin_id}/geo_locations")
def checkin_to_geo(checkin_id: int):
    svc = require_service("patrol_checkin")
    related = svc.get_related_geo_locations(checkin_id)
    return {"module": "patrol_checkin", "id": checkin_id, "related_type": "geo_location", "items": related}


@router.get("/patrol_checkin/{checkin_id}/patrol_route")
def checkin_to_route(checkin_id: int):
    svc = require_service("patrol_checkin")
    related = svc.get_related_patrol_route(checkin_id)
    return {"module": "patrol_checkin", "id": checkin_id, "related_type": "patrol_route", "items": [related] if related else []}


@router.get("/patrol_checkin/{checkin_id}/grid_member")
def checkin_to_member(checkin_id: int):
    svc = require_service("patrol_checkin")
    related = svc.get_related_grid_member(checkin_id)
    return {"module": "patrol_checkin", "id": checkin_id, "related_type": "grid_member", "items": [related] if related else []}


# ── 巡查打卡全量关联 ──
@router.get("/patrol_checkin/{checkin_id}/full")
def checkin_full(checkin_id: int):
    svc = require_service("patrol_checkin")
    return {
        "checkin": svc.get_entry(checkin_id),
        "geo_locations": svc.get_related_geo_locations(checkin_id),
        "patrol_route": svc.get_related_patrol_route(checkin_id),
        "grid_member": svc.get_related_grid_member(checkin_id),
    }


# ── 巡查路线 -> 打卡 / 网格员 / 定位 ──
@router.get("/patrol_route/{route_id}/checkins")
def route_to_checkins(route_id: int):
    svc = require_service("patrol_route")
    related = svc.get_related_checkins(route_id)
    return {"module": "patrol_route", "id": route_id, "related_type": "patrol_checkin", "items": related}


@router.get("/patrol_route/{route_id}/members")
def route_to_members(route_id: int):
    svc = require_service("patrol_route")
    related = svc.get_related_grid_members(route_id)
    return {"module": "patrol_route", "id": route_id, "related_type": "grid_member", "items": related}


@router.get("/patrol_route/{route_id}/geo_locations")
def route_to_geo(route_id: int):
    svc = require_service("patrol_route")
    related = svc.get_related_geo_locations(route_id)
    return {"module": "patrol_route", "id": route_id, "related_type": "geo_location", "items": related}


# ── 地理定位 -> 网格员 / 打卡 ──
@router.get("/geo_location/{geo_id}/grid_member")
def geo_to_member(geo_id: int):
    svc = require_service("geo_location")
    related = svc.get_related_grid_member(geo_id)
    return {"module": "geo_location", "id": geo_id, "related_type": "grid_member", "items": [related] if related else []}


@router.get("/geo_location/{geo_id}/checkins")
def geo_to_checkins(geo_id: int):
    svc = require_service("geo_location")
    related = svc.get_related_checkins(geo_id)
    return {"module": "geo_location", "id": geo_id, "related_type": "patrol_checkin", "items": related}


@router.get("/geo_location/coverage_stats")
def geo_coverage_stats():
    svc = require_service("geo_location")
    return svc.get_coverage_stats()


# ── 离线数据 -> 网格员 / 事件 ──
@router.get("/offline_data/{offline_id}/grid_member")
def offline_to_member(offline_id: int):
    svc = require_service("offline_data")
    related = svc.get_related_grid_member(offline_id)
    return {"module": "offline_data", "id": offline_id, "related_type": "grid_member", "items": [related] if related else []}


@router.get("/offline_data/sync_stats")
def offline_sync_stats():
    svc = require_service("offline_data")
    return svc.get_sync_stats()


@router.get("/offline_data/member/{member_code}")
def offline_by_member(member_code: str):
    svc = require_service("offline_data")
    related = svc.get_member_offline_records(member_code)
    return {"module": "offline_data", "member_code": member_code, "items": related}


# ── 网格员 -> 全量画像 ──
@router.get("/grid_member/{member_id}/profile")
def member_full_profile(member_id: int):
    svc = require_service("grid_member")
    return svc.get_member_full_profile(member_id)


@router.get("/grid_member/{member_id}/events")
def member_to_events(member_id: int):
    svc = require_service("grid_member")
    related = svc.get_member_events(member_id)
    return {"module": "grid_member", "id": member_id, "related_type": "event_report", "items": related}


@router.get("/grid_member/{member_id}/checkins")
def member_to_checkins(member_id: int):
    svc = require_service("grid_member")
    related = svc.get_member_checkins(member_id)
    return {"module": "grid_member", "id": member_id, "related_type": "patrol_checkin", "items": related}


@router.get("/grid_member/{member_id}/geo_locations")
def member_to_geo(member_id: int):
    svc = require_service("grid_member")
    related = svc.get_member_geo_locations(member_id)
    return {"module": "grid_member", "id": member_id, "related_type": "geo_location", "items": related}


@router.get("/grid_member/{member_id}/offline_data")
def member_to_offline(member_id: int):
    svc = require_service("grid_member")
    related = svc.get_member_offline_data(member_id)
    return {"module": "grid_member", "id": member_id, "related_type": "offline_data", "items": related}


# ── 超时追踪 -> 事件 / 调度 / 处置日志 ──
@router.get("/overdue_track/{track_id}/event")
def overdue_to_event(track_id: int):
    svc = require_service("overdue_track")
    related = svc.get_related_event(track_id)
    return {"module": "overdue_track", "id": track_id, "related_type": "event_report", "items": [related] if related else []}


@router.get("/overdue_track/{track_id}/dispatch")
def overdue_to_dispatch(track_id: int):
    svc = require_service("overdue_track")
    related = svc.get_related_dispatch(track_id)
    return {"module": "overdue_track", "id": track_id, "related_type": "event_dispatch", "items": [related] if related else []}


@router.get("/overdue_track/{track_id}/disposal_log")
def overdue_to_disposal_log(track_id: int):
    svc = require_service("overdue_track")
    related = svc.get_related_disposal_log(track_id)
    return {"module": "overdue_track", "id": track_id, "related_type": "disposal_log", "items": [related] if related else []}


# ── 超时追踪全量关联 ──
@router.get("/overdue_track/{track_id}/full")
def overdue_full(track_id: int):
    svc = require_service("overdue_track")
    entry = svc.get_entry(track_id)
    return {
        "track": entry,
        "event": svc.get_related_event(track_id),
        "dispatch": svc.get_related_dispatch(track_id),
        "disposal_log": svc.get_related_disposal_log(track_id),
    }


# ── 回访 -> 事件 / 调度 ──
@router.get("/feedback_record/{fb_id}/event")
def feedback_to_event(fb_id: int):
    svc = require_service("feedback_record")
    related = svc.get_related_event(fb_id)
    return {"module": "feedback_record", "id": fb_id, "related_type": "event_report", "items": [related] if related else []}


@router.get("/feedback_record/{fb_id}/dispatch")
def feedback_to_dispatch(fb_id: int):
    svc = require_service("feedback_record")
    related = svc.get_related_dispatch(fb_id)
    return {"module": "feedback_record", "id": fb_id, "related_type": "event_dispatch", "items": [related] if related else []}


# ── 回访满意度统计 ──
@router.get("/feedback_record/satisfaction_stats")
def feedback_satisfaction():
    svc = require_service("feedback_record")
    return svc.get_satisfaction_stats()


# ── 交接班 -> 人员 ──
@router.get("/work_shift/{shift_id}/outgoing_member")
def shift_to_outgoing(shift_id: int):
    svc = require_service("work_shift")
    related = svc.get_related_outgoing_member(shift_id)
    return {"module": "work_shift", "id": shift_id, "related_type": "grid_member", "items": [related] if related else []}


@router.get("/work_shift/{shift_id}/incoming_member")
def shift_to_incoming(shift_id: int):
    svc = require_service("work_shift")
    related = svc.get_related_incoming_member(shift_id)
    return {"module": "work_shift", "id": shift_id, "related_type": "grid_member", "items": [related] if related else []}


@router.get("/work_shift/{shift_id}/events")
def shift_to_events(shift_id: int):
    svc = require_service("work_shift")
    related = svc.get_related_events(shift_id)
    return {"module": "work_shift", "id": shift_id, "related_type": "event_report", "items": related}


# ── 巡护看板 -> 网格汇总 ──
@router.get("/patrol_board/{board_id}/grid_summary")
def board_grid_summary(board_id: int):
    svc = require_service("patrol_board")
    return svc.get_grid_summary(board_id)


# ── 全局跨模块数据链路 —— 一口气返回所有模块间的关联概览 ──
@router.get("/global_links")
def global_links():
    """获取全局跨模块数据链路概览。"""
    links = [
        {
            "name": "事件上报→事件调度",
            "from": "event_report",
            "to": "event_dispatch",
            "description": "事件上报后自动创建调度记录，派发至对应部门",
            "field": "对应事件",
        },
        {
            "name": "事件调度→处置日志",
            "from": "event_dispatch",
            "to": "disposal_log",
            "description": "调度派发后自动创建处置日志，记录处置措施",
            "field": "对应事件",
        },
        {
            "name": "事件调度→回访记录",
            "from": "event_dispatch",
            "to": "feedback_record",
            "description": "调度反馈后自动创建回访记录，追踪居民满意度",
            "field": "对应事件",
        },
        {
            "name": "处置日志→事件上报",
            "from": "disposal_log",
            "to": "event_report",
            "description": "处置完成后自动更新事件状态为已办结",
            "field": "对应事件",
        },
        {
            "name": "巡查打卡→地理定位",
            "from": "patrol_checkin",
            "to": "geo_location",
            "description": "打卡时自动采集地理定位数据",
            "field": "网格员编号",
        },
        {
            "name": "巡查打卡→巡查路线",
            "from": "patrol_checkin",
            "to": "patrol_route",
            "description": "打卡点位关联到所属巡查路线",
            "field": "打卡点位",
        },
        {
            "name": "巡查打卡→网格员",
            "from": "patrol_checkin",
            "to": "grid_member",
            "description": "打卡记录关联到执行巡查的网格员",
            "field": "网格员编号",
        },
        {
            "name": "巡查路线→巡查打卡",
            "from": "patrol_route",
            "to": "patrol_checkin",
            "description": "路线执行时自动生成打卡点位",
            "field": "巡查点位",
        },
        {
            "name": "离线数据→网格员",
            "from": "offline_data",
            "to": "grid_member",
            "description": "离线记录关联到对应网格员",
            "field": "网格员编号",
        },
        {
            "name": "离线数据→事件上报",
            "from": "offline_data",
            "to": "event_report",
            "description": "离线同步后自动生成事件记录",
            "field": "网格员编号",
        },
        {
            "name": "超时追踪→事件上报",
            "from": "overdue_track",
            "to": "event_report",
            "description": "超时记录关联到对应事件",
            "field": "对应事件",
        },
        {
            "name": "超时追踪→事件调度",
            "from": "overdue_track",
            "to": "event_dispatch",
            "description": "超时记录关联到调度记录",
            "field": "对应事件",
        },
        {
            "name": "网格员→地理定位",
            "from": "grid_member",
            "to": "geo_location",
            "description": "网格员巡查轨迹实时定位",
            "field": "人员编号",
        },
        {
            "name": "交接班→网格员",
            "from": "work_shift",
            "to": "grid_member",
            "description": "交接班记录关联交班人和接班人",
            "field": "人员姓名",
        },
        {
            "name": "回访记录→事件上报",
            "from": "feedback_record",
            "to": "event_report",
            "description": "不满意回访触发事件重新办理",
            "field": "对应事件",
        },
    ]
    return {"count": len(links), "links": links}