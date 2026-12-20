export function orgApiPath(orgId: string, suffix: string): string {
  const normalized = suffix.startsWith('/') ? suffix.slice(1) : suffix
  return `/orgs/${encodeURIComponent(orgId)}/${normalized}`
}