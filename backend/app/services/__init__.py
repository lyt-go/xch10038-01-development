"""领域服务注册表：通用资源路由按模块 key 分派到独立业务服务。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.grid_define import GridDefineService
from app.services.grid_member import GridMemberService
from app.services.patrol_route import PatrolRouteService
from app.services.event_report import EventReportService
from app.services.event_dispatch import EventDispatchService
from app.services.disposal_log import DisposalLogService
from app.services.photo_upload import PhotoUploadService
from app.services.geo_location import GeoLocationService
from app.services.urgency_eval import UrgencyEvalService
from app.services.feedback_record import FeedbackRecordService
from app.services.periodic_stat import PeriodicStatService
from app.services.event_category import EventCategoryService
from app.services.notification import NotificationService
from app.services.work_shift import WorkShiftService
from app.services.offline_data import OfflineDataService
from app.services.patrol_checkin import PatrolCheckinService
from app.services.public_report import PublicReportService
from app.services.overdue_track import OverdueTrackService
from app.services.department import DepartmentService
from app.services.patrol_board import PatrolBoardService

SERVICES: dict[str, BaseModuleService] = {
    "grid_define": GridDefineService(),
    "grid_member": GridMemberService(),
    "patrol_route": PatrolRouteService(),
    "event_report": EventReportService(),
    "event_dispatch": EventDispatchService(),
    "disposal_log": DisposalLogService(),
    "photo_upload": PhotoUploadService(),
    "geo_location": GeoLocationService(),
    "urgency_eval": UrgencyEvalService(),
    "feedback_record": FeedbackRecordService(),
    "periodic_stat": PeriodicStatService(),
    "event_category": EventCategoryService(),
    "notification": NotificationService(),
    "work_shift": WorkShiftService(),
    "offline_data": OfflineDataService(),
    "patrol_checkin": PatrolCheckinService(),
    "public_report": PublicReportService(),
    "overdue_track": OverdueTrackService(),
    "department": DepartmentService(),
    "patrol_board": PatrolBoardService(),
}


def service_for(module: str) -> BaseModuleService | None:
    return SERVICES.get(module)
