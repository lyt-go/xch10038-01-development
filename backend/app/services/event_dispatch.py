"""事件调度领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class EventDispatchService(BaseModuleService):
    MODULE = "event_dispatch"
    ENTITY = "调度记录"
    OPERATION_TERM = "派发指派"
    ACTION_HOLD = None
    LIST_FIELDS = ["调度编号", "对应事件", "指派部门", "处置时限", "调度说明", "调度人", "调度时间", "备注说明"]
    REQUIRED_FIELDS = ["调度编号", "对应事件", "指派部门"]
    STATUS_ORDER = ["待派发", "已派发", "已签收", "已反馈"]
    ACTION_RULES = {"派发指派": "已派发", "签收确认": "已签收", "提交反馈": "已反馈"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "派发指派":
            self._auto_create_disposal_log(entry)
            self._auto_create_notification(entry)
        if entry and action == "已反馈":
            self._auto_create_feedback(entry)
        return result

    def _auto_create_disposal_log(self, dispatch: dict) -> None:
        """派发指派时自动创建处置中日志。"""
        log_rows = store.rows("disposal_log")
        next_id = max((int(r.get("id", 0)) for r in log_rows), default=0) + 1
        log_entry = {
            "id": next_id,
            "status": "处置中",
            "pending": True,
            "abnormal": False,
            "日志编号": f"LOG-{next_id:04d}",
            "对应事件": dispatch.get("对应事件", ""),
            "处置措施": f"调度 {dispatch.get('调度编号')} 已派发至 {dispatch.get('指派部门')}",
            "处置结果": "待处置",
            "现场照片": "",
            "处置人": dispatch.get("调度人", ""),
            "处置时间": dispatch.get("调度时间", ""),
            "备注说明": f"由调度 {dispatch.get('调度编号')} 自动创建",
        }
        with store.edit("disposal_log"):
            store.rows("disposal_log").append(log_entry)

    def _auto_create_notification(self, dispatch: dict) -> None:
        """派发指派时自动发送消息通知。"""
        notif_rows = store.rows("notification")
        next_id = max((int(r.get("id", 0)) for r in notif_rows), default=0) + 1
        notif_entry = {
            "id": next_id,
            "status": "待发送",
            "pending": True,
            "abnormal": False,
            "通知编号": f"NOTF-{next_id:04d}",
            "接收人": dispatch.get("指派部门", ""),
            "通知类型": "事件调度",
            "通知内容": f"事件 {dispatch.get('对应事件')} 已派发至 {dispatch.get('指派部门')}",
            "发送状态": "待发送",
            "发送人": dispatch.get("调度人", "系统"),
            "发送时间": dispatch.get("调度时间", ""),
            "备注说明": f"由调度 {dispatch.get('调度编号')} 自动生成",
        }
        with store.edit("notification"):
            store.rows("notification").append(notif_entry)

    def _auto_create_feedback(self, dispatch: dict) -> None:
        """调度提交反馈后自动创建回访记录。"""
        fb_rows = store.rows("feedback_record")
        next_id = max((int(r.get("id", 0)) for r in fb_rows), default=0) + 1
        fb_entry = {
            "id": next_id,
            "status": "待回访",
            "pending": True,
            "abnormal": False,
            "回访编号": f"FB-{next_id:04d}",
            "对应事件": dispatch.get("对应事件", ""),
            "回访方式": "电话回访",
            "满意度": "待评价",
            "居民意见": "",
            "回访人": "",
            "回访时间": dispatch.get("调度时间", ""),
            "备注说明": f"由调度 {dispatch.get('调度编号')} 反馈后自动创建",
        }
        with store.edit("feedback_record"):
            store.rows("feedback_record").append(fb_entry)

    def get_related_disposal_logs(self, dispatch_id: int) -> list[dict]:
        """查询调度关联的处置日志。"""
        dispatch = self.get_entry(dispatch_id)
        if not dispatch:
            return []
        event_code = dispatch.get("对应事件", "")
        log_rows = store.rows("disposal_log")
        return [r for r in log_rows if r.get("对应事件") == event_code]

    def get_related_feedback(self, dispatch_id: int) -> list[dict]:
        """查询调度关联的回访记录。"""
        dispatch = self.get_entry(dispatch_id)
        if not dispatch:
            return []
        event_code = dispatch.get("对应事件", "")
        fb_rows = store.rows("feedback_record")
        return [r for r in fb_rows if r.get("对应事件") == event_code]

    def get_related_event(self, dispatch_id: int) -> dict | None:
        """查询调度关联的事件上报。"""
        dispatch = self.get_entry(dispatch_id)
        if not dispatch:
            return None
        event_code = dispatch.get("对应事件", "")
        event_rows = store.rows("event_report")
        for r in event_rows:
            if r.get("事件编号") == event_code:
                return r
        return None