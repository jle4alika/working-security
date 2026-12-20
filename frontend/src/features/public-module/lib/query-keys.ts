export const publicModuleQueryKeys = {
  all: ['public-module'] as const,
  detail: (code: string) => [...publicModuleQueryKeys.all, code] as const,
}