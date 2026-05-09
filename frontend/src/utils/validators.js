import { z } from 'zod'

export const loginSchema = z.object({
  username: z.string().min(4, '请输入至少 4 位用户名').max(30, '用户名不能超过 30 位'),
  password: z.string().min(6, '请输入至少 6 位密码').max(64, '密码不能超过 64 位'),
})

export const profileSchema = z.object({
  display_name: z.string().min(2, '姓名至少 2 个字').max(40, '姓名不能超过 40 个字'),
  email: z.string().email('邮箱格式不正确').or(z.literal('')).optional(),
  phone: z.string().regex(/^1\d{10}$/, '手机号格式不正确').or(z.literal('')).optional(),
  department: z.string().max(80, '部门不能超过 80 个字').or(z.literal('')).optional(),
})

export const contentSchema = z.object({
  title: z.string().min(1, '标题不能为空').max(120, '标题不能超过 120 个字'),
  subtitle: z.string().max(180, '副标题不能超过 180 个字').or(z.literal('')).optional(),
  description: z.string().max(1000, '说明不能超过 1000 个字').or(z.literal('')).optional(),
  action_url: z.string().max(240, '链接不能超过 240 个字').or(z.literal('')).optional(),
})

export const validateWithSchema = (schema, data) => {
  const result = schema.safeParse(data)
  if (result.success) return ''
  return result.error.errors[0]?.message || '提交内容格式不正确'
}
