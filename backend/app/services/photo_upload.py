"""现场拍照领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PhotoUploadService(BaseModuleService):
    MODULE = "photo_upload"
    ENTITY = "照片记录"
    OPERATION_TERM = "上传照片"
    ACTION_HOLD = None
    LIST_FIELDS = ["照片编号", "对应事件", "拍摄位置", "拍摄方向", "照片描述", "文件大小", "拍摄人", "拍摄时间"]
    REQUIRED_FIELDS = ["照片编号", "对应事件", "拍摄位置"]
    STATUS_ORDER = ["已拍摄", "已上传", "已审核", "已归档"]
    ACTION_RULES = {"上传照片": "已上传", "审核通过": "已审核", "归档照片": "已归档"}
    NEGATIVE_ACTIONS = []
