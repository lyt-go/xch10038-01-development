"""紧急评估领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class UrgencyEvalService(BaseModuleService):
    MODULE = "urgency_eval"
    ENTITY = "评估记录"
    OPERATION_TERM = "确认评估"
    ACTION_HOLD = None
    LIST_FIELDS = ["评估编号", "对应事件", "影响范围", "安全风险", "建议等级", "评估人", "评估时间", "备注说明"]
    REQUIRED_FIELDS = ["评估编号", "对应事件", "影响范围"]
    STATUS_ORDER = ["待评估", "已评估", "紧急升级", "已降级"]
    ACTION_RULES = {"确认评估": "已评估", "紧急升级": "紧急升级", "降级处理": "已降级"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "紧急升级":
            self._notify_escalation(entry)
        return result

    def _notify_escalation(self, eval_entry: dict) -> None:
        """紧急升级时发送通知。"""
        notif_rows = store.rows("notification")
        next_id = max((int(r.get("id", 0)) for r in notif_rows), default=0) + 1
        notif_entry = {
            "id": next_id,
            "status": "待发送",
            "pending": True,
            "abnormal": False,
            "通知编号": f"NOTF-{next_id:04d}",
            "接收人": "调度员",
            "通知类型": "紧急升级",
            "通知内容": f"事件 {eval_entry.get('对应事件')} 已紧急升级，请优先处理",
            "发送状态": "待发送",
            "发送人": eval_entry.get("评估人", "系统"),
            "发送时间": eval_entry.get("评估时间", ""),
            "备注说明": f"由紧急评估 {eval_entry.get('评估编号')} 升级生成",
        }
        with store.edit("notification"):
            store.rows("notification").append(notif_entry)

    def get_related_event(self, eval_id: int) -> dict | None:
        """查询紧急评估关联的事件。"""
        eval_entry = self.get_entry(eval_id)
        if not eval_entry:
            return None
        event_code = eval_entry.get("对应事件", "")
        event_rows = store.rows("event_report")
        for r in event_rows:
            if r.get("事件编号") == event_code:
                return r
        return None