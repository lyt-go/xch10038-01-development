"""处置日志领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class DisposalLogService(BaseModuleService):
    MODULE = "disposal_log"
    ENTITY = "处置记录"
    OPERATION_TERM = "完成处置"
    ACTION_HOLD = None
    LIST_FIELDS = ["日志编号", "对应事件", "处置措施", "处置结果", "现场照片", "处置人", "处置时间", "备注说明"]
    REQUIRED_FIELDS = ["日志编号", "对应事件", "处置措施"]
    STATUS_ORDER = ["处置中", "已完成", "需转办", "已退回"]
    ACTION_RULES = {"完成处置": "已完成", "申请转办": "需转办", "退回事件": "已退回"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "完成处置":
            self._auto_update_event_status(entry)
        return result

    def _auto_update_event_status(self, log_entry: dict) -> None:
        """处置完成后自动将事件状态更新为已办结。"""
        event_code = log_entry.get("对应事件", "")
        with store.edit("event_report"):
            event_rows = store.rows("event_report")
            for r in event_rows:
                if r.get("事件编号") == event_code and r["status"] == "处置中":
                    r["status"] = "已办结"
                    r["pending"] = False
                    break

    def get_related_event(self, log_id: int) -> dict | None:
        """查询处置日志关联的事件上报。"""
        log = self.get_entry(log_id)
        if not log:
            return None
        event_code = log.get("对应事件", "")
        event_rows = store.rows("event_report")
        for r in event_rows:
            if r.get("事件编号") == event_code:
                return r
        return None

    def get_related_dispatch(self, log_id: int) -> dict | None:
        """查询处置日志关联的事件调度。"""
        log = self.get_entry(log_id)
        if not log:
            return None
        event_code = log.get("对应事件", "")
        dispatch_rows = store.rows("event_dispatch")
        for r in dispatch_rows:
            if r.get("对应事件") == event_code:
                return r
        return None