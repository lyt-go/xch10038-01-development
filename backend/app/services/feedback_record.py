"""回访记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class FeedbackRecordService(BaseModuleService):
    MODULE = "feedback_record"
    ENTITY = "回访记录"
    OPERATION_TERM = "完成回访"
    ACTION_HOLD = None
    LIST_FIELDS = ["回访编号", "对应事件", "回访方式", "满意度", "居民意见", "回访人", "回访时间", "备注说明"]
    REQUIRED_FIELDS = ["回访编号", "对应事件", "回访方式"]
    STATUS_ORDER = ["待回访", "已回访", "不满意", "已重办"]
    ACTION_RULES = {"完成回访": "已回访", "标记不满意": "不满意", "重新办理": "已重办"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "重新办理":
            self._auto_reopen_event(entry)
        return result

    def _auto_reopen_event(self, feedback: dict) -> None:
        """重新办理时将关联事件状态回退到处置中。"""
        event_code = feedback.get("对应事件", "")
        event_rows = store.rows("event_report")
        with store.edit("event_report"):
            for r in event_rows:
                if r.get("事件编号") == event_code:
                    r["status"] = "处置中"
                    r["pending"] = True
                    break

    def get_related_event(self, feedback_id: int) -> dict | None:
        """查询回访关联的事件上报。"""
        fb = self.get_entry(feedback_id)
        if not fb:
            return None
        event_code = fb.get("对应事件", "")
        event_rows = store.rows("event_report")
        for r in event_rows:
            if r.get("事件编号") == event_code:
                return r
        return None

    def get_related_dispatch(self, feedback_id: int) -> dict | None:
        """查询回访关联的事件调度。"""
        fb = self.get_entry(feedback_id)
        if not fb:
            return None
        event_code = fb.get("对应事件", "")
        dispatch_rows = store.rows("event_dispatch")
        for r in dispatch_rows:
            if r.get("对应事件") == event_code:
                return r
        return None

    def get_satisfaction_stats(self) -> dict:
        """获取满意度统计。"""
        rows = store.rows("feedback_record")
        stats = {"total": len(rows), "satisfied": 0, "unsatisfied": 0, "pending": 0}
        for r in rows:
            s = r.get("status", "")
            if s == "已回访" and r.get("满意度") == "满意":
                stats["satisfied"] += 1
            elif s == "不满意":
                stats["unsatisfied"] += 1
            elif s == "待回访":
                stats["pending"] += 1
        return stats