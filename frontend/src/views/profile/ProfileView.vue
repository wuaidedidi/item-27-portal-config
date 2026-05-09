<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { authApi } from '../../api/modules'
import { useAuthStore } from '../../stores/auth'
import { roleLabels } from '../../utils/roles'
import { profileSchema, validateWithSchema } from '../../utils/validators'

const auth = useAuthStore()
const loading = ref(false)
const profileForm = reactive({
  display_name: '',
  email: '',
  phone: '',
  department: '',
  avatar_url: '',
})
const passwordForm = reactive({
  old_password: '',
  new_password: '',
})

const syncForm = () => {
  Object.assign(profileForm, {
    display_name: auth.user?.display_name || '',
    email: auth.user?.email || '',
    phone: auth.user?.phone || '',
    department: auth.user?.department || '',
    avatar_url: auth.user?.avatar_url || '',
  })
}

const saveProfile = async () => {
  const error = validateWithSchema(profileSchema, profileForm)
  if (error) {
    ElMessage.error({ message: error, grouping: true })
    return
  }
  loading.value = true
  try {
    const data = await authApi.updateMe(profileForm)
    auth.setUser(data)
    ElMessage.success('个人资料已更新')
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

const changePassword = async () => {
  if (!passwordForm.old_password || passwordForm.new_password.length < 6) {
    ElMessage.error({ message: '请输入至少 6 位的新旧密码', grouping: true })
    return
  }
  loading.value = true
  try {
    await authApi.updatePassword(passwordForm)
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    ElMessage.success('密码已更新')
  } catch {
    // 统一拦截器已提示
  } finally {
    loading.value = false
  }
}

onMounted(syncForm)
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="page-title">
      <div>
        <h1>个人中心</h1>
        <p>维护个人资料与登录密码，资料更新后会同步顶部账号信息</p>
      </div>
      <el-tag>{{ roleLabels[auth.user?.role] }}</el-tag>
    </div>

    <section class="content-grid">
      <div class="surface" style="padding: 20px;">
        <div class="toolbar">
          <h3 style="margin: 0;">个人资料</h3>
        </div>
        <el-form class="profile-form" :model="profileForm" label-position="top">
          <div class="form-grid">
            <el-form-item label="姓名" required>
              <el-input v-model="profileForm.display_name" />
            </el-form-item>
            <el-form-item label="部门">
              <el-input v-model="profileForm.department" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="profileForm.phone" />
            </el-form-item>
          </div>
          <el-button type="primary" @click="saveProfile">保存资料</el-button>
        </el-form>
      </div>

      <aside class="surface" style="padding: 20px;">
        <div class="toolbar">
          <h3 style="margin: 0;">修改密码</h3>
        </div>
        <el-form label-position="top" style="max-width: 460px;">
          <el-form-item label="原密码" required>
            <el-input v-model="passwordForm.old_password" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码" required>
            <el-input v-model="passwordForm.new_password" type="password" show-password />
          </el-form-item>
          <el-button type="primary" plain @click="changePassword">更新密码</el-button>
        </el-form>
      </aside>
    </section>
  </div>
</template>

<style scoped>
.profile-form {
  max-width: 960px;
}
</style>
