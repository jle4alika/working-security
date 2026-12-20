export const auditQueryKeys = {
  list: (orgId: string) => ['audit', 'list', orgId] as const,
  detail: (orgId: string, auditId: string) => ['audit', 'detail', orgId, auditId] as const,
  items: (orgId: string, auditId: string) => ['audit', 'items', orgId, auditId] as const,
  checklist: (orgId: string) => ['audit', 'checklist', orgId] as const,
  plan: (orgId: string, auditId: string) => ['audit', 'plan', orgId, auditId] as const,
  publicReport: (token: string) => ['public-audit', token] as const,
}
