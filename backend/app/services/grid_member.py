"""网格员管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class GridMemberService(BaseModuleService):
    MODULE = "grid_member"
    ENTITY = "人员档案"
    OPERATION_TERM = "确认上岗"
    ACTION_HOLD = None
    LIST_FIELDS = ["人员编号", "人员姓名", "所属网格", "岗位类型", "联系方式", "值班状态", "登记人", "备注说明"]
    REQUIRED_FIELDS = ["人员编号", "人员姓名", "所属网格"]
    STATUS_ORDER = ["待确认", "在岗", "轮休", "已调离"]
    ACTION_RULES = {"确认上岗": "在岗", "安排轮休": "轮休", "登记调离": "已调离"}
    NEGATIVE_ACTIONS = []

    def get_member_events(self, member_id: int) -> list[dict]:
        """查询网格员上报的事件。"""
        member = self.get_entry(member_id)
        if not member:
            return []
        member_name = member.get("人员姓名", "")
        event_rows = store.rows("event_report")
        return [r for r in event_rows if r.get("上报人") == member_name]

    def get_member_checkins(self, member_id: int) -> list[dict]:
        """查询网格员的巡查打卡记录。"""
        member = self.get_entry(member_id)
        if not member:
            return []
        member_code = member.get("人员编号", "")
        checkin_rows = store.rows("patrol_checkin")
        return [r for r in checkin_rows if r.get("网格员编号") == member_code]

    def get_member_geo_locations(self, member_id: int) -> list[dict]:
        """查询网格员的地理定位记录。"""
        member = self.get_entry(member_id)
        if not member:
            return []
        member_code = member.get("人员编号", "")
        geo_rows = store.rows("geo_location")
        return [r for r in geo_rows if r.get("对应人员") == member_code]

    def get_member_offline_data(self, member_id: int) -> list[dict]:
        """查询网格员的离线数据。"""
        member = self.get_entry(member_id)
        if not member:
            return []
        member_code = member.get("人员编号", "")
        offline_rows = store.rows("offline_data")
        return [r for r in offline_rows if r.get("网格员编号") == member_code]

    def get_member_work_shifts(self, member_id: int) -> list[dict]:
        """查询网格员的交接班记录。"""
        member = self.get_entry(member_id)
        if not member:
            return []
        member_name = member.get("人员姓名", "")
        shift_rows = store.rows("work_shift")
        return [r for r in shift_rows
                if r.get("交班人") == member_name or r.get("接班人") == member_name]

    def get_member_patrol_route(self, member_id: int) -> dict | None:
        """查询网格员所属巡查路线。"""
        member = self.get_entry(member_id)
        if not member:
            return None
        grid = member.get("所属网格", "")
        route_rows = store.rows("patrol_route")
        for r in route_rows:
            if r.get("所属网格") == grid:
                return r
        return None

    def get_member_full_profile(self, member_id: int) -> dict:
        """获取网格员全量画像（事件、打卡、定位、离线、交接）。"""
        return {
            "member": self.get_entry(member_id),
            "events": self.get_member_events(member_id),
            "checkins": self.get_member_checkins(member_id),
            "geo_locations": self.get_member_geo_locations(member_id),
            "offline_data": self.get_member_offline_data(member_id),
            "work_shifts": self.get_member_work_shifts(member_id),
            "patrol_route": self.get_member_patrol_route(member_id),
        }