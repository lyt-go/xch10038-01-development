"""周期统计领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PeriodicStatService(BaseModuleService):
    MODULE = "periodic_stat"
    ENTITY = "统计报表"
    OPERATION_TERM = "生成报表"
    ACTION_HOLD = None
    LIST_FIELDS = ["统计编号", "统计周期", "事件总数", "办结率", "平均响应时间", "主要问题", "统计人", "统计日期"]
    REQUIRED_FIELDS = ["统计编号", "统计周期", "事件总数"]
    STATUS_ORDER = ["统计中", "已生成", "已审核", "已归档"]
    ACTION_RULES = {"生成报表": "已生成", "审核通过": "已审核", "归档报表": "已归档"}
    NEGATIVE_ACTIONS = []
