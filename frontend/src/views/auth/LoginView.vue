<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../../stores/auth'
import { loginSchema, validateWithSchema } from '../../utils/validators'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const submit = async () => {
  const error = validateWithSchema(loginSchema, form)
  if (error) {
    ElMessage.error({ message: error, grouping: true })
    return
  }
  loading.value = true
  try {
    await auth.login(form)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch {
    // 错误已由拦截器处理
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <section class="login-card">
      <div class="login-brand">
        <el-tag effect="dark" type="primary">企业内部门户</el-tag>
        <h1>把企业首页、业务入口和公告发布集中管理</h1>
        <p>配置员编辑首页，内容审核后发布到员工门户；每一次入口点击、公告阅读和版本回滚都会形成可追踪的数据资产。</p>
        <div class="brand-dashboard">
          <div>
            <span>今日访问</span>
            <strong>186</strong>
          </div>
          <div>
            <span>入口点击</span>
            <strong>68</strong>
          </div>
          <div>
            <span>公告阅读</span>
            <strong>92</strong>
          </div>
        </div>
        <div class="process-line">
          <span>编辑配置</span>
          <i />
          <span>内容审核</span>
          <i />
          <span>发布门户</span>
          <i />
          <span>统计回滚</span>
        </div>
      </div>
      <div class="login-form-panel">
        <div class="form-head">
          <h2>登录管理后台</h2>
          <p>进入门户配置、发布历史与访问统计工作台</p>
        </div>
        <el-form :model="form" :rules="rules" label-position="top" @keyup.enter="submit">
          <el-form-item label="用户名" prop="username" required>
            <el-input v-model="form.username" size="large" placeholder="请输入用户名" autocomplete="username">
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item label="密码" prop="password" required>
            <el-input v-model="form.password" type="password" size="large" placeholder="请输入密码" show-password autocomplete="current-password">
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-button class="login-button" type="primary" size="large" :loading="loading" @click="submit">
            登录平台
          </el-button>
        </el-form>
      </div>
    </section>
  </div>
</template>

<style scoped>
.login-page {
  --page-padding: 32px;
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: var(--page-padding);
  background:
    linear-gradient(rgba(255, 255, 255, 0.7) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.7) 1px, transparent 1px),
    radial-gradient(circle at 18% 18%, rgba(22, 93, 255, 0.18), transparent 28%),
    radial-gradient(circle at 82% 12%, rgba(20, 184, 166, 0.16), transparent 26%),
    linear-gradient(135deg, #edf5ff 0%, #f7fbff 50%, #edf7f5 100%);
  background-size: 34px 34px, 34px 34px, auto, auto, auto;
}

.login-card {
  width: min(clamp(1060px, 78vw, 1280px), calc(100vw - var(--page-padding) * 2));
  min-height: min(clamp(600px, 68dvh, 740px), calc(100dvh - var(--page-padding) * 2));
  display: grid;
  grid-template-columns: minmax(560px, 1.08fr) minmax(420px, 0.92fr);
  overflow: hidden;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.78);
  box-shadow: 0 34px 80px rgba(15, 23, 42, 0.14);
}

.login-brand {
  padding: 54px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background:
    linear-gradient(145deg, rgba(15, 23, 42, 0.92), rgba(22, 93, 255, 0.84)),
    #0f172a;
  color: #fff;
}

.login-brand h1 {
  margin: 22px 0 16px;
  max-width: 660px;
  font-size: 42px;
  line-height: 1.18;
  letter-spacing: 0;
}

.login-brand p {
  max-width: 610px;
  color: rgba(255, 255, 255, 0.76);
  line-height: 1.8;
}

.brand-dashboard {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-top: 34px;
}

.brand-dashboard div {
  min-height: 96px;
  padding: 18px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.16);
}

.brand-dashboard span { display: block; color: rgba(255, 255, 255, 0.68); }
.brand-dashboard strong { display: block; margin-top: 12px; font-size: 30px; }

.process-line {
  margin-top: 34px;
  display: flex;
  align-items: center;
  gap: 10px;
  color: rgba(255, 255, 255, 0.82);
  font-size: 13px;
}

.process-line i {
  width: 36px;
  height: 1px;
  background: rgba(255, 255, 255, 0.38);
}

.login-form-panel {
  padding: 56px 56px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.form-head h2 {
  margin: 0 0 8px;
  font-size: 28px;
}

.form-head p {
  margin: 0 0 28px;
  color: #667085;
}

.login-button {
  width: 100%;
  margin-top: 6px;
}

@media (max-width: 960px) {
  .login-card {
    grid-template-columns: 1fr;
    width: min(720px, calc(100vw - 32px));
  }
  .login-brand { padding: 34px; }
  .login-brand h1 { font-size: 30px; }
}

@media (max-width: 640px) {
  .login-page { --page-padding: 12px; }
  .login-card { width: calc(100vw - 24px); }
  .brand-dashboard, .process-line { display: none; }
  .login-form-panel { padding: 28px 22px; }
}
</style>
