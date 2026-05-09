<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { usersApi } from '../../api/modules'
import { useAuthStore } from '../../stores/auth'
import { roleLabels, statusLabels } from '../../utils/roles'
import { profileSchema, validateWithSchema } from '../../utils/validators'

const auth = useAuthStore()
const loading = ref(false)
const dialogVisible = ref(false)
const dialogMode = ref('create')
const users = ref([])
const editingId = ref(null)
const keyword = ref('')

const form = reactive({
  username: '',
  password: '123456',
  display_name: '',
  email: '',
  phone: '',
  department: '',
  role: 'employee',
  status: 'active',
})

const filteredUsers = computed(() => {
  if (!keyword.value) return users.value
  return users.value.filter((item) =>
    [item.username, item.display_name, item.department, item.email].filter(Boolean).some((value) => value.includes(keyword.value)),
  )
})

const loadUsers = async () => {
  loading.value = true
  try {
    users.value = await usersApi.list()
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(form, {
    username: '',
    password: '123456',
    display_name: '',
    email: '',
    phone: '',
    department: '',
    role: 'employee',
    status: 'active',
  })
}

const openDialog = (row = null) => {
  dialogMode.value = row ? 'edit' : 'create'
  editingId.value = row?.id || null
  resetForm()
  if (row) Object.assign(form, { ...row, password: '123456' })
  dialogVisible.value = true
}

const saveUser = async () => {
  const error = validateWithSchema(profileSchema, form)
  if (error) {
    ElMessage.error({ message: error, grouping: true })
    return
  }
  loading.value = true
  try {
    if (dialogMode.value === 'edit') await usersApi.update(editingId.value, form)
    else await usersApi.create(form)
    dialogVisible.value = false
    ElMessage.success(dialogMode.value === 'edit' ? '用户信息已更新' : '用户已创建')
    await loadUsers()
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

onMounted(loadUsers)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>用户管理</h1>
        <p>维护系统管理员、门户配置员、内容编辑和普通员工账号</p>
      </div>
      <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon>新建用户</el-button>
    </div>

    <section class="surface" style="padding: 18px;">
      <div class="toolbar">
        <el-input v-model="keyword" placeholder="搜索用户名、姓名、部门" style="max-width: 320px;">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button @click="loadUsers"><el-icon><Refresh /></el-icon>刷新</el-button>
      </div>
      <div class="table-wrap">
        <el-table :data="filteredUsers" stripe>
          <el-table-column prop="username" label="用户名" min-width="140" />
          <el-table-column prop="display_name" label="姓名" min-width="140" />
          <el-table-column label="角色" min-width="140">
            <template #default="{ row }">{{ roleLabels[row.role] || row.role }}</template>
          </el-table-column>
          <el-table-column label="状态" min-width="100">
            <template #default="{ row }"><el-tag :type="row.status === 'active' ? 'success' : 'info'">{{ statusLabels[row.status] }}</el-tag></template>
          </el-table-column>
          <el-table-column prop="department" label="部门" min-width="150" show-overflow-tooltip />
          <el-table-column prop="email" label="邮箱" min-width="200" show-overflow-tooltip />
          <el-table-column label="操作" fixed="right" width="120">
            <template #default="{ row }">
              <el-button size="small" text type="primary" @click="openDialog(row)">编辑</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'edit' ? '编辑用户' : '新建用户'" width="680px">
      <el-form :model="form" label-position="top">
        <div class="form-grid">
          <el-form-item label="用户名" required>
            <el-input v-model="form.username" :disabled="dialogMode === 'edit'" />
          </el-form-item>
          <el-form-item v-if="dialogMode === 'create'" label="初始密码" required>
            <el-input v-model="form.password" type="password" show-password />
          </el-form-item>
          <el-form-item label="姓名" required>
            <el-input v-model="form.display_name" />
          </el-form-item>
          <el-form-item label="部门">
            <el-input v-model="form.department" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="form.email" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="form.phone" />
          </el-form-item>
          <el-form-item label="角色" required>
            <el-select v-model="form.role" :disabled="editingId === auth.user?.id || form.username === 'admin'">
              <el-option label="系统管理员" value="system_admin" />
              <el-option label="门户配置员" value="portal_configurator" />
              <el-option label="内容编辑" value="content_editor" />
              <el-option label="普通员工" value="employee" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态" required>
            <el-select v-model="form.status" :disabled="editingId === auth.user?.id || form.username === 'admin'">
              <el-option label="启用" value="active" />
              <el-option label="停用" value="disabled" />
            </el-select>
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
