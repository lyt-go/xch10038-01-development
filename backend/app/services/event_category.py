"""事件分类领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EventCategoryService(BaseModuleService):
    MODULE = "event_category"
    ENTITY = "分类条目"
    OPERATION_TERM = "确认生效"
    ACTION_HOLD = None
    LIST_FIELDS = ["分类编号", "分类名称", "父级分类", "处置部门", "处置时限", "紧急程度", "登记人", "备注说明"]
    REQUIRED_FIELDS = ["分类编号", "分类名称", "父级分类"]
    STATUS_ORDER = ["待确认", "已生效", "已调整", "已停用"]
    ACTION_RULES = {"确认生效": "已生效", "调整分类": "已调整", "标记停用": "已停用"}
    NEGATIVE_ACTIONS = []
