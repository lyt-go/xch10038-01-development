"""巡查路线领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class PatrolRouteService(BaseModuleService):
    MODULE = "patrol_route"
    ENTITY = "路线方案"
    OPERATION_TERM = "发布路线"
    ACTION_HOLD = None
    LIST_FIELDS = ["路线编号", "所属网格", "巡查点位", "计划时长", "巡查频次", "编制人", "编制日期", "备注说明"]
    REQUIRED_FIELDS = ["路线编号", "所属网格", "巡查点位"]
    STATUS_ORDER = ["编制中", "已发布", "执行中", "已调整"]
    ACTION_RULES = {"发布路线": "已发布", "开始执行": "执行中", "调整路线": "已调整"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "开始执行":
            self._ensure_checkins(entry)
        return result

    def _ensure_checkins(self, route: dict) -> None:
        """路线开始执行时，为每个巡查点位预置待打卡记录。"""
        points_raw = route.get("巡查点位", "")
        if not points_raw:
            return
        member_rows = store.rows("grid_member")
        grid = route.get("所属网格", "")
        matching_members = [r for r in member_rows if r.get("所属网格") == grid]
        member_code = matching_members[0].get("人员编号", "") if matching_members else "UNKNOWN"
        points = [p.strip() for p in points_raw.split(",") if p.strip()]
        with store.edit("patrol_checkin"):
            checkin_rows = store.rows("patrol_checkin")
            for point in points:
                next_id = max((int(r.get("id", 0)) for r in checkin_rows), default=0) + 1
                checkin_rows.append({
                    "id": next_id,
                    "status": "已打卡",
                    "pending": True,
                    "abnormal": False,
                    "打卡编号": f"CK-{next_id:04d}",
                    "网格员编号": member_code,
                    "打卡点位": point,
                    "打卡时间": "",
                    "位置坐标": "",
                    "终端信息": "",
                    "记录人": route.get("编制人", ""),
                    "备注说明": f"由路线 {route.get('路线编号')} 执行时生成",
                })

    def get_related_checkins(self, route_id: int) -> list[dict]:
        """查询路线关联的巡查打卡记录。"""
        route = self.get_entry(route_id)
        if not route:
            return []
        points = [p.strip() for p in route.get("巡查点位", "").split(",") if p.strip()]
        checkin_rows = store.rows("patrol_checkin")
        return [r for r in checkin_rows if r.get("打卡点位") in points]

    def get_related_grid_members(self, route_id: int) -> list[dict]:
        """查询路线关联的网格员。"""
        route = self.get_entry(route_id)
        if not route:
            return []
        grid = route.get("所属网格", "")
        member_rows = store.rows("grid_member")
        return [r for r in member_rows if r.get("所属网格") == grid]

    def get_related_geo_locations(self, route_id: int) -> list[dict]:
        """查询路线关联的地理定位。"""
        route = self.get_entry(route_id)
        if not route:
            return []
        grid = route.get("所属网格", "")
        member_rows = self.get_related_grid_members(route_id)
        member_codes = [r.get("人员编号", "") for r in member_rows]
        geo_rows = store.rows("geo_location")
        return [r for r in geo_rows if r.get("对应人员") in member_codes]