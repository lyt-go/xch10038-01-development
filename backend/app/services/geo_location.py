"""地理定位领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class GeoLocationService(BaseModuleService):
    MODULE = "geo_location"
    ENTITY = "定位记录"
    OPERATION_TERM = "确认覆盖"
    ACTION_HOLD = None
    LIST_FIELDS = ["定位编号", "对应人员", "经纬度", "定位精度", "移动速度", "定位时间", "终端信息", "备注说明"]
    REQUIRED_FIELDS = ["定位编号", "对应人员", "经纬度"]
    STATUS_ORDER = ["已采集", "正常覆盖", "覆盖盲区", "已补充"]
    ACTION_RULES = {"确认覆盖": "正常覆盖", "标记盲区": "覆盖盲区", "安排补充": "已补充"}
    NEGATIVE_ACTIONS = []

    def get_related_grid_member(self, geo_id: int) -> dict | None:
        """查询地理定位关联的网格员。"""
        geo = self.get_entry(geo_id)
        if not geo:
            return None
        member_code = geo.get("对应人员", "")
        member_rows = store.rows("grid_member")
        for r in member_rows:
            if r.get("人员编号") == member_code:
                return r
        return None

    def get_related_checkins(self, geo_id: int) -> list[dict]:
        """查询地理定位关联的巡查打卡。"""
        geo = self.get_entry(geo_id)
        if not geo:
            return []
        member_code = geo.get("对应人员", "")
        checkin_rows = store.rows("patrol_checkin")
        return [r for r in checkin_rows if r.get("网格员编号") == member_code]

    def get_coverage_stats(self) -> dict:
        """获取按网格划分的覆盖统计。"""
        geo_rows = store.rows("geo_location")
        member_rows = store.rows("grid_member")
        by_grid: dict[str, dict] = {}
        for geo in geo_rows:
            member_code = geo.get("对应人员", "")
            for m in member_rows:
                if m.get("人员编号") == member_code:
                    grid = m.get("所属网格", "未知")
                    if grid not in by_grid:
                        by_grid[grid] = {"total": 0, "normal": 0, "blind": 0, "补充": 0}
                    by_grid[grid]["total"] += 1
                    if geo.get("status") == "正常覆盖":
                        by_grid[grid]["normal"] += 1
                    elif geo.get("status") == "覆盖盲区":
                        by_grid[grid]["blind"] += 1
                    elif geo.get("status") == "已补充":
                        by_grid[grid]["补充"] += 1
                    break
        return {"by_grid": by_grid, "total_locations": len(geo_rows)}