"""交接班领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class WorkShiftService(BaseModuleService):
    MODULE = "work_shift"
    ENTITY = "交接记录"
    OPERATION_TERM = "开始交接"
    ACTION_HOLD = None
    LIST_FIELDS = ["交接编号", "交班人", "接班人", "未办事件", "注意事项", "交接时间", "确认人", "备注说明"]
    REQUIRED_FIELDS = ["交接编号", "交班人", "接班人"]
    STATUS_ORDER = ["待交接", "已交接", "已确认", "有争议"]
    ACTION_RULES = {"开始交接": "已交接", "确认交接": "已确认", "标记争议": "有争议"}
    NEGATIVE_ACTIONS = []

    def get_related_outgoing_member(self, shift_id: int) -> dict | None:
        """查询交接班关联的交班网格员。"""
        shift = self.get_entry(shift_id)
        if not shift:
            return None
        name = shift.get("交班人", "")
        member_rows = store.rows("grid_member")
        for r in member_rows:
            if r.get("人员姓名") == name:
                return r
        return None

    def get_related_incoming_member(self, shift_id: int) -> dict | None:
        """查询交接班关联的接班网格员。"""
        shift = self.get_entry(shift_id)
        if not shift:
            return None
        name = shift.get("接班人", "")
        member_rows = store.rows("grid_member")
        for r in member_rows:
            if r.get("人员姓名") == name:
                return r
        return None

    def get_related_events(self, shift_id: int) -> list[dict]:
        """查询交接班关联的未办事件。"""
        shift = self.get_entry(shift_id)
        if not shift:
            return []
        events_str = shift.get("未办事件", "")
        if not events_str:
            return []
        event_codes = [e.strip() for e in events_str.split(",") if e.strip()]
        event_rows = store.rows("event_report")
        return [r for r in event_rows if r.get("事件编号") in event_codes]