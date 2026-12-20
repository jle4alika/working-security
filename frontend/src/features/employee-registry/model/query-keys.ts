export const m05QueryKeys = {
  employees: (orgId: string, includeArchived: boolean) =>
    ['m05', orgId, 'employees', includeArchived] as const,
  departments: (orgId: string) => ['m05', orgId, 'departments'] as const,
  importJob: (orgId: string, jobId: string) => ['m05', orgId, 'import', jobId] as const,
}