export const adminQueryKeys = {
  leads: ['admin', 'leads'] as const,
  auditLog: (params: Record<string, string | number | undefined>) =>
    ['admin', 'audit-log', params] as const,
  checklist: (params: Record<string, string | undefined>) => ['admin', 'checklist', params] as const,
  referenceEditions: ['admin', 'reference-editions'] as const,
  sfrActivities: ['admin', 'sfr-activities'] as const,
  riskLevels: ['admin', 'risk-levels'] as const,
  referenceImportJob: (jobId: string) => ['admin', 'reference-import-job', jobId] as const,
}