<template>
  <div class="app-shell">
    <aside class="app-side">
      <h1 class="app-title">社区网格化事件巡查上报系统</h1>
      <nav class="nav-list">
        <RouterLink v-for="item in navItems" :key="item.path" :to="item.path" class="nav-item">
          {{ item.label }}
        </RouterLink>
      </nav>
    </aside>
    <main class="app-main">
      <header class="app-head">
        <span class="head-desc">网格员、社区管理员和事件调度员共同巡查社区网格，上报城市管理事件，追踪处置进度后按网格生成统计分析。</span>
      </header>
      <RouterView :key="$route.path" />
    </main>
  </div>
</template>

<script setup lang="ts">
const navItems = [{ label: "运营概览", path: "/" }, { label: "网格划分", path: "/grid_define" }, { label: "网格员管理", path: "/grid_member" }, { label: "巡查路线", path: "/patrol_route" }, { label: "事件上报", path: "/event_report" }, { label: "事件调度", path: "/event_dispatch" }, { label: "处置日志", path: "/disposal_log" }, { label: "现场拍照", path: "/photo_upload" }, { label: "地理定位", path: "/geo_location" }, { label: "紧急评估", path: "/urgency_eval" }, { label: "回访记录", path: "/feedback_record" }, { label: "周期统计", path: "/periodic_stat" }, { label: "事件分类", path: "/event_category" }, { label: "消息通知", path: "/notification" }, { label: "交接班", path: "/work_shift" }, { label: "离线数据", path: "/offline_data" }, { label: "巡查打卡", path: "/patrol_checkin" }, { label: "市民上报", path: "/public_report" }, { label: "超时追踪", path: "/overdue_track" }, { label: "部门管理", path: "/department" }, { label: "巡护看板", path: "/patrol_board" }]
</script>
