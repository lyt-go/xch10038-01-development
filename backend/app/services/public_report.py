"""市民上报领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class PublicReportService(BaseModuleService):
    MODULE = "public_report"
    ENTITY = "市民上报"
    OPERATION_TERM = "受理上报"
    ACTION_HOLD = None
    LIST_FIELDS = ["上报编号", "上报人", "上报内容", "联系手机", "所在位置", "受理人", "受理时间", "备注说明"]
    REQUIRED_FIELDS = ["上报编号", "上报人", "上报内容"]
    STATUS_ORDER = ["待受理", "已受理", "已核实", "已回复"]
    ACTION_RULES = {"受理上报": "已受理", "核实确认": "已核实", "回复市民": "已回复"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "受理上报":
            self._auto_create_event(entry)
        return result

    def _auto_create_event(self, report: dict) -> None:
        """市民上报受理后自动创建事件记录。"""
        event_rows = store.rows("event_report")
        next_id = max((int(r.get("id", 0)) for r in event_rows), default=0) + 1
        event_entry = {
            "id": next_id,
            "status": "已上报",
            "pending": True,
            "abnormal": False,
            "事件编号": f"EVEN-{next_id:04d}",
            "事件类型": "市民上报事件",
            "发生位置": report.get("所在位置", ""),
            "详细描述": report.get("上报内容", ""),
            "紧急程度": "一般",
            "上报人": report.get("上报人", ""),
            "上报时间": report.get("受理时间", ""),
            "备注说明": f"由市民上报 {report.get('上报编号')} 转办生成",
        }
        with store.edit("event_report"):
            store.rows("event_report").append(event_entry)