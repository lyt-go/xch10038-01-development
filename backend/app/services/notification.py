"""消息通知领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class NotificationService(BaseModuleService):
    MODULE = "notification"
    ENTITY = "通知记录"
    OPERATION_TERM = "确认发送"
    ACTION_HOLD = None
    LIST_FIELDS = ["通知编号", "接收人", "通知类型", "通知内容", "发送状态", "发送人", "发送时间", "备注说明"]
    REQUIRED_FIELDS = ["通知编号", "接收人", "通知类型"]
    STATUS_ORDER = ["待发送", "已发送", "已送达", "发送失败"]
    ACTION_RULES = {"确认发送": "已发送", "标记送达": "已送达", "重发通知": "发送失败"}
    NEGATIVE_ACTIONS = []