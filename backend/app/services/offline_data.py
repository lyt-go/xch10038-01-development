"""离线数据领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class OfflineDataService(BaseModuleService):
    MODULE = "offline_data"
    ENTITY = "离线记录"
    OPERATION_TERM = "手动同步"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "网格员编号", "离线事件", "同步状态", "数据量", "最后同步", "记录人", "备注说明"]
    REQUIRED_FIELDS = ["记录编号", "网格员编号", "离线事件"]
    STATUS_ORDER = ["离线缓存", "同步中", "已同步", "同步失败"]
    ACTION_RULES = {"手动同步": "同步中", "确认同步": "已同步", "重试同步": "同步失败"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "确认同步":
            self._auto_sync_events(entry)
        return result

    def _auto_sync_events(self, offline: dict) -> None:
        """离线数据同步后自动将事件记录到事件上报。"""
        member_code = offline.get("网格员编号", "")
        offline_event = offline.get("离线事件", "")
        if not offline_event:
            return
        event_rows = store.rows("event_report")
        next_id = max((int(r.get("id", 0)) for r in event_rows), default=0) + 1
        event_entry = {
            "id": next_id,
            "status": "已上报",
            "pending": True,
            "abnormal": False,
            "事件编号": f"EVENT-{next_id:04d}",
            "事件类型": "离线同步事件",
            "发生位置": offline_event,
            "详细描述": f"离线记录 {offline.get('记录编号')} 同步生成",
            "紧急程度": "一般",
            "上报人": member_code,
            "上报时间": offline.get("最后同步", ""),
            "备注说明": f"由离线数据 {offline.get('记录编号')} 同步生成",
        }
        with store.edit("event_report"):
            store.rows("event_report").append(event_entry)

    def get_related_grid_member(self, offline_id: int) -> dict | None:
        """查询离线数据关联的网格员。"""
        offline = self.get_entry(offline_id)
        if not offline:
            return None
        member_code = offline.get("网格员编号", "")
        member_rows = store.rows("grid_member")
        for r in member_rows:
            if r.get("人员编号") == member_code:
                return r
        return None

    def get_member_offline_records(self, member_code: str) -> list[dict]:
        """按网格员编号查询离线记录。"""
        offline_rows = store.rows("offline_data")
        return [r for r in offline_rows if r.get("网格员编号") == member_code]

    def get_sync_stats(self) -> dict:
        """获取离线数据同步统计。"""
        rows = store.rows("offline_data")
        stats = {"total": len(rows), "cached": 0, "syncing": 0, "synced": 0, "failed": 0}
        for r in rows:
            s = r.get("status", "")
            if s == "离线缓存":
                stats["cached"] += 1
            elif s == "同步中":
                stats["syncing"] += 1
            elif s == "已同步":
                stats["synced"] += 1
            elif s == "同步失败":
                stats["failed"] += 1
        return stats