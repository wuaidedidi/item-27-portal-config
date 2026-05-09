<script setup>
import { ElMessage } from 'element-plus'
import { statsApi } from '../api/modules'

const props = defineProps({
  data: {
    type: Object,
    required: true,
  },
  interactive: {
    type: Boolean,
    default: true,
  },
})

const track = async (eventType, item, targetType) => {
  if (!props.interactive) return
  try {
    await statsApi.track({
      event_type: eventType,
      target_type: targetType,
      target_key: item.content_key,
      target_title: item.title,
    })
    ElMessage.success(eventType === 'read' ? '公告阅读已记录' : '点击已记录')
  } catch {
    // 统一拦截器已提示
  }
}
</script>

<template>
  <section class="portal-preview">
    <div class="portal-hero">
      <div>
        <el-tag effect="dark" type="primary">{{ data.portal?.hero_tagline || '企业门户' }}</el-tag>
        <h2>{{ data.portal?.brand_name || '企业门户' }}</h2>
        <p>{{ data.portal?.slogan }}</p>
        <p>{{ data.portal?.intro }}</p>
        <div class="portal-data-strip">
          <div>
            <strong>{{ data.metrics?.visit_count || 0 }}</strong>
            <small>累计访问</small>
          </div>
          <div>
            <strong>{{ data.metrics?.click_count || 0 }}</strong>
            <small>入口点击</small>
          </div>
          <div>
            <strong>{{ data.metrics?.read_count || 0 }}</strong>
            <small>公告阅读</small>
          </div>
        </div>
      </div>
      <div class="preview-list">
        <article v-for="banner in data.banners" :key="banner.content_key" class="preview-card">
          <el-tag size="small" type="warning">{{ banner.badge || '公告' }}</el-tag>
          <h3>{{ banner.title }}</h3>
          <p>{{ banner.subtitle || banner.description }}</p>
          <el-button size="small" type="primary" text @click="track('read', banner, 'banner')">
            {{ banner.action_text || '查看公告' }}
          </el-button>
        </article>
      </div>
    </div>

    <div class="portal-section">
      <div class="action-grid">
        <article v-for="action in data.quick_actions" :key="action.content_key" class="soft-card">
          <div class="metric-top">
            <h3>{{ action.title }}</h3>
            <el-icon :size="22" :color="action.color || '#165dff'">
              <component :is="action.icon || 'Grid'" />
            </el-icon>
          </div>
          <p>{{ action.subtitle || action.description }}</p>
          <el-button size="small" type="primary" plain @click="track('click', action, 'quick_action')">
            {{ action.action_text || '进入' }}
          </el-button>
        </article>
      </div>
    </div>

    <div class="portal-section">
      <div class="card-grid">
        <article v-for="card in data.cards" :key="card.content_key" class="soft-card">
          <el-tag size="small">{{ card.badge || '内容' }}</el-tag>
          <h3>{{ card.title }}</h3>
          <p>{{ card.description }}</p>
        </article>
      </div>
    </div>
  </section>
</template>
