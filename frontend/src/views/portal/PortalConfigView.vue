<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { portalApi } from '../../api/modules'
import PortalPreview from '../../components/PortalPreview.vue'
import { contentSchema, validateWithSchema } from '../../utils/validators'

const loading = ref(false)
const activeTab = ref('portal')
const portalData = ref({ portal: {}, cards: [], banners: [], quick_actions: [], navigation_items: [], metrics: {} })
const dialogVisible = ref(false)
const publishVisible = ref(false)
const dialogMode = ref('create')
const currentType = ref('quick_action')
const editingId = ref(null)

const portalForm = reactive({
  brand_name: '',
  slogan: '',
  intro: '',
  hero_tagline: '',
  primary_color: '#165dff',
  accent_color: '#0f172a',
  layout_mode: 'split',
  theme_mode: 'light',
})

const contentForm = reactive({
  title: '',
  subtitle: '',
  description: '',
  summary: '',
  content: '',
  icon: 'Grid',
  badge: '',
  color: '#165dff',
  action_text: '打开',
  action_url: '',
  route: '',
  link_url: '',
  cover_url: '',
  open_mode: 'internal',
  parent_key: '',
  sort_order: 1,
})

const publishForm = reactive({
  title: '门户首页发布',
  summary: '同步本次首页配置、入口、公告、导航和内容卡片更新。',
})

const tabs = [
  { type: 'quick_action', key: 'quick_actions', label: '业务入口管理', icon: 'Link' },
  { type: 'banner', key: 'banners', label: '横幅公告管理', icon: 'Bell' },
  { type: 'navigation', key: 'navigation_items', label: '导航菜单管理', icon: 'Menu' },
  { type: 'card', key: 'cards', label: '内容卡片管理', icon: 'Postcard' },
]

const currentList = computed(() => {
  const config = tabs.find((item) => item.type === activeTab.value)
  return config ? portalData.value[config.key] || [] : []
})

const currentTabName = computed(() => tabs.find((item) => item.type === currentType.value)?.label || '内容')

const resetContentForm = () => {
  Object.assign(contentForm, {
    title: '',
    subtitle: '',
    description: '',
    summary: '',
    content: '',
    icon: 'Grid',
    badge: '',
    color: '#165dff',
    action_text: '打开',
    action_url: '',
    route: '',
    link_url: '',
    cover_url: '',
    open_mode: 'internal',
    parent_key: '',
    sort_order: 1,
  })
}

const syncPortalForm = () => {
  Object.assign(portalForm, portalData.value.portal || {})
}

const loadPortal = async () => {
  loading.value = true
  try {
    portalData.value = await portalApi.current()
    syncPortalForm()
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const savePortal = async () => {
  loading.value = true
  try {
    portalData.value = await portalApi.updatePortal(portalForm)
    syncPortalForm()
    ElMessage.success('门户配置已保存')
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const openDialog = (type, row = null) => {
  currentType.value = type
  dialogMode.value = row ? 'edit' : 'create'
  editingId.value = row?.id || null
  resetContentForm()
  if (row) {
    Object.assign(contentForm, {
      ...row,
      action_url: row.action_url || '',
      route: row.route || '',
      link_url: row.link_url || '',
      cover_url: row.cover_url || '',
      parent_key: row.parent_key || '',
    })
  }
  dialogVisible.value = true
}

const saveContent = async () => {
  const error = validateWithSchema(contentSchema, contentForm)
  if (error) {
    ElMessage.error({ message: error, grouping: true })
    return
  }
  const payload = { ...contentForm }
  loading.value = true
  try {
    if (dialogMode.value === 'edit') await portalApi.update(currentType.value, editingId.value, payload)
    else await portalApi.create(currentType.value, payload)
    dialogVisible.value = false
    ElMessage.success(dialogMode.value === 'edit' ? '内容已保存' : '内容已创建')
    await loadPortal()
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const removeContent = async (type, row) => {
  try {
    await ElMessageBox.confirm(`确认删除「${row.title}」吗？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
    await portalApi.remove(type, row.id)
    ElMessage.success('删除成功')
    await loadPortal()
  } catch (error) {
    if (error !== 'cancel') {
      // 统一拦截器已提示
    }
  }
}

const publish = async () => {
  loading.value = true
  try {
    await portalApi.publish(publishForm)
    publishVisible.value = false
    ElMessage.success('发布成功')
    await loadPortal()
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

onMounted(loadPortal)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>门户首页配置</h1>
        <p>编辑首页布局、业务入口、公告、快捷操作、导航菜单和内容卡片</p>
      </div>
      <div style="display: flex; gap: 10px;">
        <el-button @click="loadPortal"><el-icon><Refresh /></el-icon>刷新</el-button>
        <el-button type="primary" @click="publishVisible = true"><el-icon><Upload /></el-icon>发布门户</el-button>
      </div>
    </div>

    <section class="content-grid">
      <PortalPreview :data="portalData" :interactive="false" />

      <div class="surface" style="padding: 18px;">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="首页布局配置" name="portal">
            <el-form class="compact-form" :model="portalForm" label-position="top">
              <div class="form-grid">
                <el-form-item class="full" label="门户名称" required>
                  <el-input v-model="portalForm.brand_name" placeholder="请输入门户名称" />
                </el-form-item>
                <el-form-item class="full" label="门户标语" required>
                  <el-input v-model="portalForm.slogan" placeholder="请输入门户标语" />
                </el-form-item>
                <el-form-item class="full" label="门户介绍" required>
                  <el-input v-model="portalForm.intro" type="textarea" :rows="4" placeholder="请输入门户介绍" />
                </el-form-item>
                <el-form-item label="首屏标签">
                  <el-input v-model="portalForm.hero_tagline" />
                </el-form-item>
                <el-form-item label="布局模式">
                  <el-select v-model="portalForm.layout_mode">
                    <el-option label="分栏布局" value="split" />
                    <el-option label="聚合布局" value="compact" />
                  </el-select>
                </el-form-item>
              </div>
              <el-button type="primary" @click="savePortal">保存首页配置</el-button>
            </el-form>
          </el-tab-pane>

          <el-tab-pane v-for="tab in tabs" :key="tab.type" :label="tab.label" :name="tab.type">
            <div class="toolbar">
              <div>
                <h3 style="margin: 0;">{{ tab.label }}</h3>
                <p style="margin: 6px 0 0; color: #667085;">新增、编辑后会进入待发布状态，发布后展示给员工门户。</p>
              </div>
              <el-button type="primary" @click="openDialog(tab.type)">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
            <div class="table-wrap">
              <el-table :data="currentList" stripe>
                <el-table-column label="名称" min-width="180" show-overflow-tooltip>
                  <template #default="{ row }">
                    <strong>{{ row.title }}</strong>
                    <div style="color: #667085; font-size: 12px;">{{ row.subtitle || row.summary }}</div>
                  </template>
                </el-table-column>
                <el-table-column label="标记" min-width="100">
                  <template #default="{ row }"><el-tag size="small">{{ row.badge || '默认' }}</el-tag></template>
                </el-table-column>
                <el-table-column prop="sort_order" label="排序" min-width="90" />
                <el-table-column label="状态" min-width="120">
                  <template #default="{ row }">
                    <el-tag :type="row.status === 'published' ? 'success' : 'warning'">
                      {{ row.status === 'published' ? '已发布' : '待发布' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" fixed="right" width="180">
                  <template #default="{ row }">
                    <el-button size="small" text type="primary" @click="openDialog(tab.type, row)">编辑</el-button>
                    <el-button size="small" text type="danger" @click="removeContent(tab.type, row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="`${dialogMode === 'edit' ? '编辑' : '新增'}${currentTabName}`" width="760px">
      <el-form :model="contentForm" label-position="top">
        <div class="form-grid">
          <el-form-item label="标题" required>
            <el-input v-model="contentForm.title" placeholder="请输入标题" />
          </el-form-item>
          <el-form-item label="副标题">
            <el-input v-model="contentForm.subtitle" placeholder="请输入副标题" />
          </el-form-item>
          <el-form-item class="full" label="说明">
            <el-input v-model="contentForm.description" type="textarea" :rows="3" placeholder="请输入说明" />
          </el-form-item>
          <el-form-item label="图标">
            <el-select v-model="contentForm.icon">
              <el-option label="网格" value="Grid" />
              <el-option label="公告" value="Bell" />
              <el-option label="数据" value="DataLine" />
              <el-option label="人员" value="User" />
              <el-option label="流程" value="Switch" />
            </el-select>
          </el-form-item>
          <el-form-item label="标签">
            <el-input v-model="contentForm.badge" placeholder="如 高频 / 公告" />
          </el-form-item>
          <el-form-item label="操作文案">
            <el-input v-model="contentForm.action_text" />
          </el-form-item>
          <el-form-item label="跳转地址">
            <el-input v-model="contentForm.action_url" placeholder="/apps/oa" />
          </el-form-item>
          <el-form-item label="排序" required>
            <el-input-number v-model="contentForm.sort_order" :min="0" :max="9999" style="width: 100%;" />
          </el-form-item>
          <el-form-item label="主色">
            <el-color-picker v-model="contentForm.color" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveContent">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="publishVisible" title="发布门户首页" width="560px">
      <el-form :model="publishForm" label-position="top">
        <el-form-item label="发布标题" required>
          <el-input v-model="publishForm.title" />
        </el-form-item>
        <el-form-item label="发布说明">
          <el-input v-model="publishForm.summary" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="publishVisible = false">取消</el-button>
        <el-button type="primary" @click="publish">确认发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>
