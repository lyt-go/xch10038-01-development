# 社区网格化事件巡查上报系统

网格员、社区管理员和事件调度员共同巡查社区网格，上报城市管理事件，追踪处置进度后按网格生成统计分析。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 网格划分 | `grid_define` | 网格档案 | 网格编号、网格名称、所属社区 |
| 网格员管理 | `grid_member` | 人员档案 | 人员编号、人员姓名、所属网格 |
| 巡查路线 | `patrol_route` | 路线方案 | 路线编号、所属网格、巡查点位 |
| 事件上报 | `event_report` | 事件记录 | 事件编号、事件类型、发生位置 |
| 事件调度 | `event_dispatch` | 调度记录 | 调度编号、对应事件、指派部门 |
| 处置日志 | `disposal_log` | 处置记录 | 日志编号、对应事件、处置措施 |
| 现场拍照 | `photo_upload` | 照片记录 | 照片编号、对应事件、拍摄位置 |
| 地理定位 | `geo_location` | 定位记录 | 定位编号、对应人员、经纬度 |
| 紧急评估 | `urgency_eval` | 评估记录 | 评估编号、对应事件、影响范围 |
| 回访记录 | `feedback_record` | 回访记录 | 回访编号、对应事件、回访方式 |
| 周期统计 | `periodic_stat` | 统计报表 | 统计编号、统计周期、事件总数 |
| 事件分类 | `event_category` | 分类条目 | 分类编号、分类名称、父级分类 |
| 消息通知 | `notification` | 通知记录 | 通知编号、接收人、通知类型 |
| 交接班 | `work_shift` | 交接记录 | 交接编号、交班人、接班人 |
| 离线数据 | `offline_data` | 离线记录 | 记录编号、网格员编号、离线事件 |
| 巡查打卡 | `patrol_checkin` | 打卡记录 | 打卡编号、网格员编号、打卡点位 |
| 市民上报 | `public_report` | 市民上报 | 上报编号、上报人、上报内容 |
| 超时追踪 | `overdue_track` | 超时记录 | 记录编号、对应事件、处置时限 |
| 部门管理 | `department` | 部门档案 | 部门编号、部门名称、负责人 |
| 巡护看板 | `patrol_board` | 看板数据 | 看板编号、所属网格、统计日期 |

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。
