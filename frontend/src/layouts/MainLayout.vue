<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { roleLabels, canManageUsers, canOperatePortal } from '../utils/roles'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const menus = computed(() => {
  const role = auth.user?.role
  const items = [
    { path: '/dashboard', label: '工作台', icon: 'DataBoard', show: true },
    { path: '/portal/config', label: '门户配置', icon: 'Operation', show: canOperatePortal(role) },
    { path: '/statistics', label: '访问统计', icon: 'TrendCharts', show: canOperatePortal(role) },
    { path: '/history', label: '发布历史', icon: 'Clock', show: canOperatePortal(role) },
    { path: '/users', label: '用户管理', icon: 'UserFilled', show: canManageUsers(role) },
    { path: '/profile', label: '个人中心', icon: 'Avatar', show: true },
  ]
  return items.filter((item) => item.show)
})

const logout = () => {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand-block">
        <div class="brand-mark">企</div>
        <div>
          <strong>企业门户配置</strong>
          <span>Portal Console</span>
        </div>
      </div>
      <nav class="side-nav">
        <router-link
          v-for="item in menus"
          :key="item.path"
          :to="item.path"
          :class="{ active: route.path === item.path }"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
    </aside>

    <main class="main-shell">
      <header class="topbar">
        <div>
          <span class="topbar-kicker">{{ roleLabels[auth.user?.role] || '成员' }}</span>
          <h2>{{ route.meta.title || '工作台' }}</h2>
        </div>
        <el-dropdown trigger="click">
          <button class="user-chip">
            <el-avatar :size="34">{{ auth.user?.display_name?.slice(0, 1) }}</el-avatar>
            <span>{{ auth.user?.display_name }}</span>
            <el-icon><ArrowDown /></el-icon>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="router.push('/profile')">个人中心</el-dropdown-item>
              <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  display: grid;
  grid-template-columns: 256px minmax(0, 1fr);
  min-height: 100dvh;
  width: 100%;
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100dvh;
  padding: 20px 16px;
  background: rgba(15, 23, 42, 0.94);
  color: #fff;
}

.brand-block {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  padding: 8px;
}

.brand-mark {
  width: 42px;
  height: 42px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #165dff, #14b8a6);
  font-weight: 700;
}

.brand-block strong { display: block; }
.brand-block span { display: block; color: rgba(255, 255, 255, 0.62); font-size: 12px; margin-top: 4px; }

.side-nav {
  display: grid;
  gap: 8px;
}

.side-nav a {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.74);
  transition: background 0.18s ease, color 0.18s ease;
}

.side-nav a:hover,
.side-nav a.active {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

.main-shell {
  min-width: 0;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 76px;
  padding: 14px 24px;
  background: rgba(248, 250, 252, 0.82);
  backdrop-filter: blur(18px);
  border-bottom: 1px solid rgba(15, 23, 42, 0.08);
}

.topbar h2 {
  margin: 4px 0 0;
  font-size: 20px;
}

.topbar-kicker {
  font-size: 12px;
  color: #667085;
}

.user-chip {
  border: 1px solid rgba(15, 23, 42, 0.1);
  background: #fff;
  height: 44px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 4px 12px 4px 6px;
  cursor: pointer;
}

@media (max-width: 900px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar {
    position: relative;
    height: auto;
    padding: 12px;
  }
  .side-nav {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .side-nav a {
    justify-content: center;
  }
  .side-nav a span { display: none; }
}
</style>
