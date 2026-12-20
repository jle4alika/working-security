import { ChevronDownIcon } from 'lucide-react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'

import { useOrganizations, useSetActiveOrganization } from '@/features/org-context'
import { Button } from '@/shared/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { Skeleton } from '@/shared/ui/skeleton'

function pathForOrganization(pathname: string, fromOrgId: string, toOrgId: string): string {
  const prefix = `/cabinet/${fromOrgId}`
  const suffix = pathname.startsWith(prefix) ? pathname.slice(prefix.length) : ''
  const moduleRoot = suffix.replace(/^(\/m\d{2})\/.+$/, '$1')
  return `/cabinet/${toOrgId}${moduleRoot}`
}

export function OrgSwitcher() {
  const { orgId } = useParams<{ orgId: string }>()
  const location = useLocation()
  const navigate = useNavigate()
  const { data: orgs, isLoading } = useOrganizations()
  const setActive = useSetActiveOrganization()

  if (isLoading) {
    return <Skeleton className="h-10 w-full" />
  }

  const current = orgs?.find((o) => o.id === orgId) ?? orgs?.[0]

  if (!orgs?.length) {
    return <span className="text-sm text-muted-foreground">Нет организаций</span>
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline" size="sm" className="w-full max-w-none justify-between">
          <span className="truncate">{current?.name ?? 'Организация'}</span>
          <ChevronDownIcon data-icon="inline-end" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-72">
        {orgs.map((org) => (
          <DropdownMenuItem
            key={org.id}
            onSelect={() => {
              if (!orgId) return
              void setActive.mutateAsync(org.id)
              navigate(pathForOrganization(location.pathname, orgId, org.id), { replace: true })
            }}
          >
            <span className="truncate">{org.name}</span>
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}