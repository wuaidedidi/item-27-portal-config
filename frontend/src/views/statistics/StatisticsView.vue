<script setup>
import { computed, onMounted, ref } from 'vue'
import { dashboardApi, historyApi } from '../../api/modules'

const loading = ref(false)
const stats = ref([])
const overview = ref({ cards: [] })

const typeLabel = {
  visit: '访问',
  click: '点击',
  read: '阅读',
  exposure: '曝光',
}

const targetLabel = {
  portal: '门户首页',
  quick_action: '快捷入口',
  banner: '横幅公告',
}

const loadData = async () => {
  loading.value = true
  try {
    const [access, dashboard] = await Promise.all([historyApi.access(), dashboardApi.overview()])
    stats.value = access
    overview.value = dashboard
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const topRows = computed(() => stats.value.slice(0, 12))

onMounted(loadData)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>访问统计</h1>
        <p>汇总首页访问、入口点击与公告阅读情况</p>
      </div>
      <el-button @click="loadData"><el-icon><Refresh /></el-icon>刷新</el-button>
    </div>

    <section class="metric-grid">
      <article v-for="card in overview.cards" :key="card.label" class="metric-card">
        <div class="metric-top">
          <span>{{ card.label }}</span>
          <div class="metric-icon" :style="{ background: card.color }">
            <el-icon><component :is="card.icon" /></el-icon>
          </div>
        </div>
        <strong>{{ card.value }}</strong>
        <small>{{ card.hint }}</small>
      </article>
    </section>

    <section class="surface" style="margin-top: 18px; padding: 18px;">
      <div class="toolbar">
        <h3 style="margin: 0;">统计明细</h3>
        <el-tag>真实数据库记录</el-tag>
      </div>
      <div class="table-wrap">
        <el-table :data="topRows" stripe>
          <el-table-column prop="stat_date" label="日期" min-width="120" />
          <el-table-column label="事件类型" min-width="120">
            <template #default="{ row }">{{ typeLabel[row.event_type] || row.event_type }}</template>
          </el-table-column>
          <el-table-column label="对象类型" min-width="120">
            <template #default="{ row }">{{ targetLabel[row.target_type] || row.target_type }}</template>
          </el-table-column>
          <el-table-column prop="target_title" label="对象名称" min-width="220" show-overflow-tooltip />
          <el-table-column prop="count" label="次数" min-width="100" />
        </el-table>
      </div>
    </section>
  </div>
</template>
