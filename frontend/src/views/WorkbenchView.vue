<template>
  <section class="page" :data-module="meta.key">
    <header class="page-head">
      <div>
        <h2>{{ meta.name }}</h2>
        <p class="page-desc">{{ meta.desc }}</p>
      </div>
      <div class="page-actions">
        <button class="btn primary" data-testid="open-create" type="button" @click="openCreate">
          登记{{ meta.entity }}
        </button>
        <button class="btn" data-testid="export" type="button" @click="exportRows">
          导出{{ meta.name }}清单
        </button>
      </div>
    </header>

    <div class="stat-row">
      <article v-for="item in stats" :key="item.label" class="stat-card">
        <span class="stat-label">{{ item.label }}</span>
        <strong class="stat-value">{{ item.value }}</strong>
      </article>
    </div>

    <p class="status-legend">
      <span v-for="item in statusSummary" :key="item.status" class="legend-item">
        {{ item.status }}：{{ item.count }}
      </span>
    </p>

    <form class="filter-bar" @submit.prevent="reload">
      <label v-for="field in filterFields" :key="field" class="filter-item">
        <span>{{ field }}</span>
        <input v-model="filters[field]" :data-testid="`filter-${field}`" :placeholder="`按${field}检索`" />
      </label>
      <button class="btn" data-testid="query" type="submit">查询</button>
      <button class="btn ghost" data-testid="reset" type="button" @click="resetFilters">重置条件</button>
    </form>

    <div class="table-scroll"><table class="data-table">
      <thead>
        <tr>
          <th v-for="column in meta.fields" :key="column">{{ column }}</th>
          <th>当前状态</th>
          <th>可执行动作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="String(row.id)" :data-testid="`row-${row.id}`" :data-status="String(row.status)" :class="{ 'row-selected': selectedRowId === Number(row.id) }">
          <td v-for="column in meta.fields" :key="column">{{ row[column] ?? '—' }}</td>
          <td>{{ row.status }}</td>
          <td class="row-actions">
            <button
              v-for="action in meta.actions"
              :key="action"
              class="link"
              type="button"
              :data-testid="`action-${row.id}-${action}`"
              @click="runAction(action, row)"
            >
              {{ action }}
            </button>
            <button
              v-if="hasCrossModuleLinks"
              class="link link-highlight"
              type="button"
              :data-testid="`correlate-${row.id}`"
              @click="toggleCorrelation(row)"
            >
              {{ selectedRowId === Number(row.id) ? '收起关联' : '查看关联' }}
            </button>
          </td>
        </tr>
        <tr v-if="!rows.length">
          <td :colspan="meta.fields.length + 3" class="empty-state">
            暂无{{ meta.name }}数据，可先登记{{ meta.entity }}
          </td>
        </tr>
      </tbody>
    </table></div>

    <!-- 跨模块关联面板 -->
    <div v-if="selectedRowId && correlationData.length" class="correlation-panel" data-testid="correlation-panel">
      <h3 class="correlation-title">跨模块关联数据</h3>
      <div v-for="item in correlationData" :key="item.path" class="correlation-group">
        <h4 class="correlation-group-title">{{ item.label }} ({{ item.items.length }})</h4>
        <div v-if="item.items.length" class="table-scroll" style="max-height:300px;">
          <table class="data-table mini-table">
            <thead>
              <tr>
                <th v-for="col in item.columns" :key="col">{{ col }}</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="sub in item.items" :key="String(sub?.id)">
                <td v-for="col in item.columns" :key="col">{{ sub?.[col] ?? '—' }}</td>
                <td>{{ sub?.status ?? '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-else class="empty-state">暂无关联数据</p>
      </div>
    </div>

    <div v-if="selectedRowId && !correlationData.length && loadingCorrelation" class="correlation-panel">
      <p>加载关联数据中…</p>
    </div>

    <div v-if="showCreate" class="modal-backdrop" data-testid="create-modal">
      <form class="modal" @submit.prevent="submitCreate">
        <h3>登记{{ meta.entity }}</h3>
        <label v-for="field in meta.fields" :key="field" class="create-field">
          <span>{{ field }}</span>
          <input v-model="createValues[field]" :data-testid="`create-${field}`" :required="meta.fields.slice(0, 3).includes(field)" />
        </label>
        <div class="page-actions">
          <button class="btn" type="button" @click="showCreate = false">取消</button>
          <button class="btn primary" data-testid="submit-create" type="submit" :disabled="creating">
            {{ creating ? '提交中…' : '确认登记' }}
          </button>
        </div>
      </form>
    </div>

    <footer class="page-foot">
      <span>共 {{ total }} 条{{ meta.name }}记录</span>
      <span v-if="errorMessage" class="error-text">{{ errorMessage }}</span>
    </footer>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import {
  createEntry,
  downloadEntries,
  fetchCorrelation,
  listEntries,
  moduleMeta,
  runAction as applyAction,
} from '@/api/backend-service'
import type { EntryRow } from '@/data/types'

const props = defineProps<{ moduleKey: string }>()
const meta = moduleMeta(props.moduleKey)
const rows = ref<EntryRow[]>([])
const total = ref(0)
const errorMessage = ref('')
const filters = ref<Record<string, string>>({})
const filterFields = meta.fields.slice(0, 3)
const showCreate = ref(false)
const creating = ref(false)
const createValues = ref<Record<string, string>>({})
const selectedRowId = ref<number | null>(null)
const correlationData = ref<{ label: string; path: string; columns: string[]; items: Record<string, unknown>[] }[]>([])
const loadingCorrelation = ref(false)

const stats = computed(() => [
  { label: meta.metrics[0], value: total.value },
  { label: meta.metrics[1], value: rows.value.filter((row) => row.status === meta.statuses[1]).length },
  {
    label: meta.metrics[2],
    value: rows.value.filter((row) => row.status === (meta.statuses.includes('已确认') ? '已确认' : meta.statuses[meta.statuses.length - 1])).length,
  },
])
const statusSummary = computed(() =>
  meta.statuses.map((status) => ({
    status,
    count: rows.value.filter((row) => String(row.status) === status).length,
  })),
)

/** 哪些模块支持跨模块关联 */
const crossModuleLinks: Record<string, { label: string; columns: string[]; pathTemplate: string }[]> = {
  event_report: [
    { label: '事件调度', columns: ['调度编号', '指派部门', '处置时限'], pathTemplate: '/api/correlation/event_report/{id}/dispatches' },
    { label: '处置日志', columns: ['日志编号', '处置措施', '处置人'], pathTemplate: '/api/correlation/event_report/{id}/disposal_logs' },
    { label: '回访记录', columns: ['回访编号', '回访方式', '满意度'], pathTemplate: '/api/correlation/event_report/{id}/feedback' },
    { label: '超时追踪', columns: ['记录编号', '处置时限', '责任人'], pathTemplate: '/api/correlation/event_report/{id}/overdue' },
    { label: '现场拍照', columns: ['照片编号', '拍摄位置', '文件大小'], pathTemplate: '/api/correlation/event_report/{id}/photos' },
    { label: '紧急评估', columns: ['评估编号', '影响范围', '建议等级'], pathTemplate: '/api/correlation/event_report/{id}/urgency' },
  ],
  event_dispatch: [
    { label: '关联事件', columns: ['事件编号', '事件类型', '发生位置'], pathTemplate: '/api/correlation/event_dispatch/{id}/event' },
    { label: '处置日志', columns: ['日志编号', '处置措施', '处置人'], pathTemplate: '/api/correlation/event_dispatch/{id}/disposal_logs' },
    { label: '回访记录', columns: ['回访编号', '回访方式', '满意度'], pathTemplate: '/api/correlation/event_dispatch/{id}/feedback' },
  ],
  disposal_log: [
    { label: '关联事件', columns: ['事件编号', '事件类型', '发生位置'], pathTemplate: '/api/correlation/disposal_log/{id}/event' },
    { label: '事件调度', columns: ['调度编号', '指派部门', '处置时限'], pathTemplate: '/api/correlation/disposal_log/{id}/dispatch' },
  ],
  patrol_checkin: [
    { label: '地理定位', columns: ['定位编号', '经纬度', '定位精度'], pathTemplate: '/api/correlation/patrol_checkin/{id}/geo_locations' },
    { label: '巡查路线', columns: ['路线编号', '所属网格', '巡查点位'], pathTemplate: '/api/correlation/patrol_checkin/{id}/patrol_route' },
    { label: '网格员', columns: ['人员编号', '人员姓名', '所属网格'], pathTemplate: '/api/correlation/patrol_checkin/{id}/grid_member' },
  ],
  patrol_route: [
    { label: '巡查打卡', columns: ['打卡编号', '打卡点位', '打卡时间'], pathTemplate: '/api/correlation/patrol_route/{id}/checkins' },
    { label: '网格员', columns: ['人员编号', '人员姓名', '所属网格'], pathTemplate: '/api/correlation/patrol_route/{id}/members' },
    { label: '地理定位', columns: ['定位编号', '经纬度', '定位时间'], pathTemplate: '/api/correlation/patrol_route/{id}/geo_locations' },
  ],
  geo_location: [
    { label: '网格员', columns: ['人员编号', '人员姓名', '所属网格'], pathTemplate: '/api/correlation/geo_location/{id}/grid_member' },
    { label: '巡查打卡', columns: ['打卡编号', '打卡点位', '打卡时间'], pathTemplate: '/api/correlation/geo_location/{id}/checkins' },
  ],
  offline_data: [
    { label: '网格员', columns: ['人员编号', '人员姓名', '所属网格'], pathTemplate: '/api/correlation/offline_data/{id}/grid_member' },
  ],
  overdue_track: [
    { label: '关联事件', columns: ['事件编号', '事件类型', '发生位置'], pathTemplate: '/api/correlation/overdue_track/{id}/event' },
    { label: '事件调度', columns: ['调度编号', '指派部门', '处置时限'], pathTemplate: '/api/correlation/overdue_track/{id}/dispatch' },
    { label: '处置日志', columns: ['日志编号', '处置措施', '处置人'], pathTemplate: '/api/correlation/overdue_track/{id}/disposal_log' },
  ],
  grid_member: [
    { label: '事件上报', columns: ['事件编号', '事件类型', '发生位置'], pathTemplate: '/api/correlation/grid_member/{id}/events' },
    { label: '巡查打卡', columns: ['打卡编号', '打卡点位', '打卡时间'], pathTemplate: '/api/correlation/grid_member/{id}/checkins' },
    { label: '地理定位', columns: ['定位编号', '经纬度', '定位时间'], pathTemplate: '/api/correlation/grid_member/{id}/geo_locations' },
    { label: '离线数据', columns: ['记录编号', '离线事件', '同步状态'], pathTemplate: '/api/correlation/grid_member/{id}/offline_data' },
  ],
  feedback_record: [
    { label: '关联事件', columns: ['事件编号', '事件类型', '发生位置'], pathTemplate: '/api/correlation/feedback_record/{id}/event' },
    { label: '事件调度', columns: ['调度编号', '指派部门', '处置时限'], pathTemplate: '/api/correlation/feedback_record/{id}/dispatch' },
  ],
  work_shift: [
    { label: '交班人信息', columns: ['人员编号', '人员姓名', '岗位类型'], pathTemplate: '/api/correlation/work_shift/{id}/outgoing_member' },
    { label: '接班人信息', columns: ['人员编号', '人员姓名', '岗位类型'], pathTemplate: '/api/correlation/work_shift/{id}/incoming_member' },
  ],
  patrol_board: [
    { label: '', columns: [], pathTemplate: '' },
  ],
}

const hasCrossModuleLinks = computed(() => Boolean(crossModuleLinks[meta.key]))

function resetFilters() {
  filters.value = {}
  void reload()
}

async function exportRows() {
  errorMessage.value = ''
  try {
    await downloadEntries(meta.key, filters.value)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '导出失败'
  }
}

function openCreate() {
  createValues.value = Object.fromEntries(meta.fields.map((field) => [field, '']))
  errorMessage.value = ''
  showCreate.value = true
}

async function submitCreate() {
  creating.value = true
  errorMessage.value = ''
  try {
    const result = await createEntry(meta.key, createValues.value)
    if (!result.ok) throw new Error(result.message)
    showCreate.value = false
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '登记失败'
  } finally {
    creating.value = false
  }
}

async function runAction(action: string, row: EntryRow) {
  errorMessage.value = ''
  try {
    const result = await applyAction(meta.key, Number(row.id), action)
    if (!result.ok) throw new Error(result.message)
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '操作失败'
  }
}

async function toggleCorrelation(row: EntryRow) {
  if (selectedRowId.value === Number(row.id)) {
    selectedRowId.value = null
    correlationData.value = []
    return
  }
  selectedRowId.value = Number(row.id)
  await loadCorrelations(Number(row.id))
}

async function loadCorrelations(rowId: number) {
  loadingCorrelation.value = true
  errorMessage.value = ''
  const links = crossModuleLinks[meta.key] || []
  const results: { label: string; path: string; columns: string[]; items: Record<string, unknown>[] }[] = []

  for (const link of links) {
    const path = link.pathTemplate.replace('{id}', String(rowId))
    try {
      const data = await fetchCorrelation(path)
      const items: Record<string, unknown>[] = Array.isArray(data.items) ? data.items : (data.items ? [data.items] : [])
      results.push({ label: link.label, path, columns: link.columns, items })
    } catch {
      results.push({ label: link.label, path, columns: link.columns, items: [] })
    }
  }

  correlationData.value = results
  loadingCorrelation.value = false
}

let requestNumber = 0
async function reload() {
  const current = ++requestNumber
  errorMessage.value = ''
  try {
    const payload = await listEntries(meta.key, filters.value)
    if (current !== requestNumber) return
    rows.value = payload.items
    total.value = payload.total
  } catch (error) {
    if (current === requestNumber) errorMessage.value = error instanceof Error ? error.message : '业务列表读取失败'
  }
}

onMounted(reload)
</script>

<style scoped src="./workbench-correlation.css"></style>
