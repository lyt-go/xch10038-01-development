"""事件上报领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class EventReportService(BaseModuleService):
    MODULE = "event_report"
    ENTITY = "事件记录"
    OPERATION_TERM = "提交上报"
    ACTION_HOLD = None
    LIST_FIELDS = ["事件编号", "事件类型", "发生位置", "详细描述", "紧急程度", "上报人", "上报时间", "备注说明"]
    REQUIRED_FIELDS = ["事件编号", "事件类型", "发生位置"]
    STATUS_ORDER = ["已上报", "已受理", "处置中", "已办结"]
    ACTION_RULES = {"提交上报": "已受理", "受理事件": "处置中", "处置办结": "已办结"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "提交上报":
            self._auto_create_dispatch(entry)
        return result

    def _auto_create_dispatch(self, event: dict) -> None:
        """事件上报后自动创建待派发的调度记录。"""
        dispatch_rows = store.rows("event_dispatch")
        next_dispatch_id = max((int(r.get("id", 0)) for r in dispatch_rows), default=0) + 1
        dispatch_entry = {
            "id": next_dispatch_id,
            "status": "待派发",
            "pending": True,
            "abnormal": False,
            "调度编号": f"DISP-{next_dispatch_id:04d}",
            "对应事件": event.get("事件编号", ""),
            "指派部门": event.get("事件类型", ""),
            "处置时限": "24小时",
            "调度说明": f"事件 {event.get('事件编号')} 自动触发调度",
            "调度人": "系统",
            "调度时间": event.get("上报时间", ""),
            "备注说明": f"由事件 {event.get('事件编号')} 自动生成",
        }
        with store.edit("event_dispatch"):
            store.rows("event_dispatch").append(dispatch_entry)

    def get_related_dispatches(self, event_id: int) -> list[dict]:
        """查询事件关联的调度记录。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        dispatch_rows = store.rows("event_dispatch")
        return [r for r in dispatch_rows if r.get("对应事件") == event_code]

    def get_related_disposal_logs(self, event_id: int) -> list[dict]:
        """查询事件关联的处置日志。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        log_rows = store.rows("disposal_log")
        return [r for r in log_rows if r.get("对应事件") == event_code]

    def get_related_feedback(self, event_id: int) -> list[dict]:
        """查询事件关联的回访记录。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        feedback_rows = store.rows("feedback_record")
        return [r for r in feedback_rows if r.get("对应事件") == event_code]

    def get_related_overdue(self, event_id: int) -> list[dict]:
        """查询事件关联的超时追踪。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        overdue_rows = store.rows("overdue_track")
        return [r for r in overdue_rows if r.get("对应事件") == event_code]

    def get_related_photos(self, event_id: int) -> list[dict]:
        """查询事件关联的现场拍照。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        photo_rows = store.rows("photo_upload")
        return [r for r in photo_rows if r.get("对应事件") == event_code]

    def get_related_urgency_eval(self, event_id: int) -> list[dict]:
        """查询事件关联的紧急评估。"""
        event = self.get_entry(event_id)
        if not event:
            return []
        event_code = event.get("事件编号", "")
        eval_rows = store.rows("urgency_eval")
        return [r for r in eval_rows if r.get("对应事件") == event_code]