"""网格划分领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class GridDefineService(BaseModuleService):
    MODULE = "grid_define"
    ENTITY = "网格档案"
    OPERATION_TERM = "确认生效"
    ACTION_HOLD = None
    LIST_FIELDS = ["网格编号", "网格名称", "所属社区", "边界描述", "网格面积", "人口数量", "责任人", "备注说明"]
    REQUIRED_FIELDS = ["网格编号", "网格名称", "所属社区"]
    STATUS_ORDER = ["待确认", "已生效", "调整中", "已合并"]
    ACTION_RULES = {"确认生效": "已生效", "申请调整": "调整中", "合并网格": "已合并"}
    NEGATIVE_ACTIONS = []
