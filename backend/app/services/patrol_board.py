"""巡护看板领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.store import store


class PatrolBoardService(BaseModuleService):
    MODULE = "patrol_board"
    ENTITY = "看板数据"
    OPERATION_TERM = "生成台账"
    ACTION_HOLD = None
    LIST_FIELDS = ["看板编号", "所属网格", "统计日期", "上报总量", "办结量", "超时量", "统计人", "备注说明"]
    REQUIRED_FIELDS = ["看板编号", "所属网格", "统计日期"]
    STATUS_ORDER = ["统计中", "已汇总", "已审核", "已归档"]
    ACTION_RULES = {"生成台账": "已汇总", "审核通过": "已审核", "归档台账": "已归档"}
    NEGATIVE_ACTIONS = []

    def run_action(self, entry_id: int, action: str) -> tuple[dict | None, str]:
        result = super().run_action(entry_id, action)
        entry, message = result
        if entry and action == "生成台账":
            self._auto_fill_board_stats(entry)
        return result

    def _auto_fill_board_stats(self, board: dict) -> None:
        """生成台账时自动汇总网格数据。"""
        grid = board.get("所属网格", "")
        event_rows = store.rows("event_report")
        overdue_rows = store.rows("overdue_track")
        dispatch_rows = store.rows("event_dispatch")

        # 统计该网格关联的事件
        dispatch_event_codes = {r.get("对应事件") for r in dispatch_rows if r.get("对应事件")}
        grid_events = [e for e in event_rows if e.get("事件编号") in dispatch_event_codes]

        with store.edit("patrol_board"):
            board_rows = store.rows("patrol_board")
            for r in board_rows:
                if r["id"] == board["id"]:
                    r["上报总量"] = str(len(grid_events))
                    r["办结量"] = str(sum(1 for e in grid_events if e.get("status") == "已办结"))
                    r["超时量"] = str(len(overdue_rows))
                    break

    def get_grid_summary(self, board_id: int) -> dict:
        """获取看板对应的网格汇总数据。"""
        board = self.get_entry(board_id)
        if not board:
            return {}
        grid = board.get("所属网格", "")
        event_rows = store.rows("event_report")
        checkin_rows = store.rows("patrol_checkin")
        member_rows = store.rows("grid_member")
        route_rows = store.rows("patrol_route")

        grid_members = [r for r in member_rows if r.get("所属网格") == grid]
        member_codes = [r.get("人员编号") for r in grid_members]

        return {
            "grid": grid,
            "report_total": len(event_rows),
            "resolved_total": sum(1 for r in event_rows if r.get("status") == "已办结"),
            "member_count": len(grid_members),
            "checkin_count": sum(1 for r in checkin_rows if r.get("网格员编号") in member_codes),
            "route_count": len([r for r in route_rows if r.get("所属网格") == grid]),
        }