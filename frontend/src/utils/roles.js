export const roleLabels = {
  system_admin: '系统管理员',
  portal_configurator: '门户配置员',
  content_editor: '内容编辑',
  employee: '普通员工',
}

export const statusLabels = {
  active: '启用',
  disabled: '停用',
}

export const canOperatePortal = (role) =>
  ['system_admin', 'portal_configurator', 'content_editor'].includes(role)

export const canManageUsers = (role) => role === 'system_admin'
