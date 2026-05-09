<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { historyApi, portalApi } from '../../api/modules'

const loading = ref(false)
const histories = ref([])
const rollbackLogs = ref([])
const preview = ref(null)
const rollbackForm = reactive({ reason: '恢复到该历史发布版本' })

const loadData = async () => {
  loading.value = true
  try {
    const [publish, rollback] = await Promise.all([historyApi.publish(), historyApi.rollback()])
    histories.value = publish
    rollbackLogs.value = rollback
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const showSnapshot = (row) => {
  preview.value = JSON.parse(row.snapshot_json)
}

const rollback = async (row) => {
  try {
    await ElMessageBox.confirm(`确认回滚到 V${row.version}「${row.title}」吗？`, '回滚确认', {
      type: 'warning',
      confirmButtonText: '确认回滚',
      cancelButtonText: '取消',
    })
    await portalApi.rollback(row.id, rollbackForm)
    ElMessage.success('回滚成功')
    await loadData()
  } catch (error) {
    if (error !== 'cancel') {
      // 统一拦截器已提示
    }
  }
}

onMounted(loadData)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>发布历史</h1>
        <p>查看首页配置发布版本，必要时可回滚到历史快照</p>
      </div>
      <el-button @click="loadData"><el-icon><Refresh /></el-icon>刷新</el-button>
    </div>

    <section class="content-grid">
      <div class="surface" style="padding: 18px;">
        <div class="toolbar">
          <h3 style="margin: 0;">版本记录</h3>
          <el-tag type="success">可回滚</el-tag>
        </div>
        <el-timeline>
          <el-timeline-item
            v-for="item in histories"
            :key="item.id"
            :timestamp="new Date(item.published_at).toLocaleString()"
            placement="top"
          >
            <article class="soft-card">
              <div class="toolbar">
                <div>
                  <h3>V{{ item.version }} · {{ item.title }}</h3>
                  <p>{{ item.summary || '无发布说明' }}</p>
                  <small style="color: #667085;">发布人：{{ item.published_by_name || '系统' }}</small>
                </div>
                <div>
                  <el-button size="small" @click="showSnapshot(item)">查看快照</el-button>
                  <el-button size="small" type="primary" plain @click="rollback(item)">回滚</el-button>
                </div>
              </div>
            </article>
          </el-timeline-item>
        </el-timeline>
      </div>

      <aside class="surface" style="padding: 18px;">
        <div class="toolbar">
          <h3 style="margin: 0;">回滚记录</h3>
          <el-tag>{{ rollbackLogs.length }} 条</el-tag>
        </div>
        <div class="preview-list">
          <article v-for="log in rollbackLogs" :key="log.id" class="preview-card">
            <h3>V{{ log.from_version }} → V{{ log.to_version }}</h3>
            <p>{{ log.reason || '恢复历史版本' }}</p>
            <small style="color: #667085;">{{ log.operator_name || '系统' }} · {{ new Date(log.created_at).toLocaleString() }}</small>
          </article>
        </div>
      </aside>
    </section>

    <el-dialog v-model="preview" title="发布快照" width="760px">
      <div v-if="preview" class="preview-list">
        <article class="soft-card">
          <h3>{{ preview.portal.brand_name }}</h3>
          <p>{{ preview.portal.slogan }}</p>
        </article>
        <article class="soft-card">
          <h3>快照内容</h3>
          <p>横幅 {{ preview.banners.length }} 条，入口 {{ preview.quick_actions.length }} 个，导航 {{ preview.navigation_items.length }} 项，卡片 {{ preview.cards.length }} 张。</p>
        </article>
      </div>
      <template #footer>
        <el-button type="primary" @click="preview = null">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>
