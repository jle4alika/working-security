export const orgQueryKeys = {
  list: ['organizations'] as const,
  active: ['organizations', 'active'] as const,
  detail: (organizationId: string) => ['organizations', organizationId] as const,
}
