"""巡查打卡领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class PatrolCheckinService(BaseModuleService):
    MODULE = "patrol_checkin"
    ENTITY = "打卡记录"
    OPERATION_TERM = "确认打卡"
    ACTION_HOLD = None
    LIST_FIELDS = ["打卡编号", "网格员编号", "打卡点位", "打卡时间", "位置坐标", "终端信息", "记录人", "备注说明"]
    REQUIRED_FIELDS = ["打卡编号", "网格员编号", "打卡点位"]
    STATUS_ORDER = ["已打卡", "已确认", "遗漏点位", "已补打卡"]
    ACTION_RULES = {"确认打卡": "已确认", "标记遗漏": "遗漏点位", "补打卡": "已补打卡"}
    NEGATIVE_ACTIONS = []

    def create_entry(self, values: dict) -> tuple[dict | None, list[str]]:
        entry, missing = super().create_entry(values)
        if entry:
            self._auto_create_geo_location(entry)
        return entry, missing

    def _auto_create_geo_location(self, checkin: dict) -> None:
        """巡查打卡后自动创建地理定位记录。"""
        geo_rows = store.rows("geo_location")
        next_id = max((int(r.get("id", 0)) for r in geo_rows), default=0) + 1
        geo_entry = {
            "id": next_id,
            "status": "已采集",
            "pending": True,
            "abnormal": False,
            "定位编号": f"GEO-{next_id:04d}",
            "对应人员": checkin.get("网格员编号", ""),
            "经纬度": checkin.get("位置坐标", ""),
            "定位精度": "5米",
            "移动速度": "0",
            "定位时间": checkin.get("打卡时间", ""),
            "终端信息": checkin.get("终端信息", ""),
            "备注说明": f"由打卡 {checkin.get('打卡编号')} 自动采集",
        }
        with store.edit("geo_location"):
            store.rows("geo_location").append(geo_entry)

    def get_related_geo_locations(self, checkin_id: int) -> list[dict]:
        """查询打卡关联的地理定位记录。"""
        checkin = self.get_entry(checkin_id)
        if not checkin:
            return []
        member_code = checkin.get("网格员编号", "")
        geo_rows = store.rows("geo_location")
        return [r for r in geo_rows if r.get("对应人员") == member_code]

    def get_related_patrol_route(self, checkin_id: int) -> dict | None:
        """查询打卡关联的巡查路线（按打卡点位匹配）。"""
        checkin = self.get_entry(checkin_id)
        if not checkin:
            return None
        point = checkin.get("打卡点位", "")
        route_rows = store.rows("patrol_route")
        for r in route_rows:
            if point in str(r.get("巡查点位", "")):
                return r
        return None

    def get_related_grid_member(self, checkin_id: int) -> dict | None:
        """查询打卡关联的网格员。"""
        checkin = self.get_entry(checkin_id)
        if not checkin:
            return None
        member_code = checkin.get("网格员编号", "")
        member_rows = store.rows("grid_member")
        for r in member_rows:
            if r.get("人员编号") == member_code:
                return r
        return None