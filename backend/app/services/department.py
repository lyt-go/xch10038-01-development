"""部门管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DepartmentService(BaseModuleService):
    MODULE = "department"
    ENTITY = "部门档案"
    OPERATION_TERM = "确认档案"
    ACTION_HOLD = None
    LIST_FIELDS = ["部门编号", "部门名称", "负责人", "联系方式", "管辖范围", "响应等级", "登记人", "备注说明"]
    REQUIRED_FIELDS = ["部门编号", "部门名称", "负责人"]
    STATUS_ORDER = ["待确认", "已确认", "调整中", "已停用"]
    ACTION_RULES = {"确认档案": "已确认", "调整信息": "调整中", "标记停用": "已停用"}
    NEGATIVE_ACTIONS = []
