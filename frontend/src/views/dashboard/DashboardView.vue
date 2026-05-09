<script setup>
import { onMounted, ref } from 'vue'
import { dashboardApi, portalApi, statsApi } from '../../api/modules'
import PortalPreview from '../../components/PortalPreview.vue'
import { useAuthStore } from '../../stores/auth'
import { canOperatePortal } from '../../utils/roles'

const auth = useAuthStore()
const loading = ref(false)
const dashboard = ref({ cards: [], trend: [] })
const portal = ref({ portal: {}, cards: [], banners: [], quick_actions: [], navigation_items: [], metrics: {} })

const loadData = async () => {
  loading.value = true
  try {
    const [overview, current] = await Promise.all([dashboardApi.overview(), portalApi.current()])
    dashboard.value = overview
    portal.value = current
    await statsApi.track({
      event_type: 'visit',
      target_type: 'portal',
      target_key: 'portal_home',
      target_title: current.portal?.brand_name,
    })
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>{{ canOperatePortal(auth.role) ? '门户运营工作台' : '员工门户首页' }}</h1>
        <p>{{ canOperatePortal(auth.role) ? '查看访问、发布、回滚与公告阅读的运营状态' : '查看当前发布的企业门户内容与业务入口' }}</p>
      </div>
      <el-button v-if="canOperatePortal(auth.role)" type="primary" @click="$router.push('/portal/config')">
        <el-icon><Operation /></el-icon>
        编辑门户
      </el-button>
    </div>

    <section v-if="canOperatePortal(auth.role)" class="metric-grid">
      <article v-for="card in dashboard.cards" :key="card.label" class="metric-card">
        <div class="metric-top">
          <span>{{ card.label }}</span>
          <div class="metric-icon" :style="{ background: card.color }">
            <el-icon><component :is="card.icon" /></el-icon>
          </div>
        </div>
        <strong>{{ card.value }}</strong>
        <small>{{ card.hint }} · {{ card.trend }}</small>
      </article>
    </section>

    <section class="content-grid" style="margin-top: 18px;">
      <PortalPreview :data="portal" />
      <aside class="surface" style="padding: 18px;">
        <div class="toolbar">
          <h3 style="margin: 0;">访问趋势</h3>
          <el-tag type="success">近 7 日</el-tag>
        </div>
        <div class="trend-bars">
          <div v-for="item in dashboard.trend" :key="item.date">
            <span :style="{ height: `${Math.max(12, Math.min(100, item.value / 2))}%` }" />
            <small>{{ item.date.slice(5) }}</small>
          </div>
        </div>
        <div class="soft-card">
          <h3>今日重点</h3>
          <p>公告阅读、入口点击和首页访问已接入真实统计，发布或回滚后可在历史模块查看版本记录。</p>
        </div>
      </aside>
    </section>
  </div>
</template>
