"""超时追踪领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class OverdueTrackService(BaseModuleService):
    MODULE = "overdue_track"
    ENTITY = "超时记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "对应事件", "处置时限", "已超时间", "催办次数", "责任人", "记录人", "记录时间"]
    REQUIRED_FIELDS = ["记录编号", "对应事件", "处置时限"]
    STATUS_ORDER = ["正常", "即将超时", "已超时", "已催办"]
    ACTION_RULES = {"确认正常": "正常", "发送催办": "已超时", "升级处理": "已催办"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "升级处理":
            self._auto_create_notification(entry)
        return result

    def _auto_create_notification(self, overdue: dict) -> None:
        """超时升级时自动发送催办通知。"""
        notif_rows = store.rows("notification")
        next_id = max((int(r.get("id", 0)) for r in notif_rows), default=0) + 1
        notif_entry = {
            "id": next_id,
            "status": "待发送",
            "pending": True,
            "abnormal": False,
            "通知编号": f"NOTF-{next_id:04d}",
            "接收人": overdue.get("责任人", ""),
            "通知类型": "超时催办",
            "通知内容": f"事件 {overdue.get('对应事件')} 已超时，请立即处理",
            "发送状态": "待发送",
            "发送人": overdue.get("记录人", "系统"),
            "发送时间": overdue.get("记录时间", ""),
            "备注说明": f"由超时追踪 {overdue.get('记录编号')} 升级生成",
        }
        with store.edit("notification"):
            store.rows("notification").append(notif_entry)

    def get_related_event(self, track_id: int) -> dict | None:
        """查询超时追踪关联的事件上报。"""
        track = self.get_entry(track_id)
        if not track:
            return None
        event_code = track.get("对应事件", "")
        event_rows = store.rows("event_report")
        for r in event_rows:
            if r.get("事件编号") == event_code:
                return r
        return None

    def get_related_dispatch(self, track_id: int) -> dict | None:
        """查询超时追踪关联的事件调度。"""
        track = self.get_entry(track_id)
        if not track:
            return None
        event_code = track.get("对应事件", "")
        dispatch_rows = store.rows("event_dispatch")
        for r in dispatch_rows:
            if r.get("对应事件") == event_code:
                return r
        return None

    def get_related_disposal_log(self, track_id: int) -> dict | None:
        """查询超时追踪关联的处置日志。"""
        track = self.get_entry(track_id)
        if not track:
            return None
        event_code = track.get("对应事件", "")
        log_rows = store.rows("disposal_log")
        for r in log_rows:
            if r.get("对应事件") == event_code:
                return r
        return None

    def get_all_overdue_for_event(self, event_code: str) -> list[dict]:
        """查询某事件的所有超时追踪记录。"""
        track_rows = store.rows("overdue_track")
        return [r for r in track_rows if r.get("对应事件") == event_code]