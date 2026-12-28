import { Link, useLocation } from 'react-router-dom'

import { cabinetModulePath } from '@/shared/config/module-routes'
import {
  MODULE_GROUPS,
  type ModuleCode,
  modulesByGroup,
} from '@/shared/config/modules'
import { cn } from '@/shared/lib/utils'
import { Badge } from '@/shared/ui/badge'
import {
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '@/shared/ui/sidebar'
import { SidebarPanel } from '@/widgets/cabinet-shell/ui/sidebar-panel'

type ModuleNavProps = {
  orgId: string
}

export function ModuleNav({ orgId }: ModuleNavProps) {
  const location = useLocation()
  const groups = MODULE_GROUPS.toSorted((a, b) => a.order - b.order)

  return (
    <>
      {groups.map((group) => {
        const modules = modulesByGroup(group.key)
        if (modules.length === 0) return null
        const extended = group.key === 'extended'
        return (
          <SidebarGroup key={group.key} className="px-2 py-0">
            <SidebarGroupLabel
              className={cn(
                'px-1 text-xs font-semibold uppercase tracking-wide text-sidebar-foreground/65',
                extended && 'text-extended',
              )}
            >
              {group.title}
            </SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarPanel variant={extended ? 'extended' : 'default'}>
                <SidebarMenu className="gap-0.5">
                  {modules.map((module) => {
                    const href = cabinetModulePath(orgId, module.code as ModuleCode)
                    const isActive =
                      location.pathname === href || location.pathname.startsWith(`${href}/`)
                    return (
                      <SidebarMenuItem key={module.code}>
                        <SidebarMenuButton asChild isActive={isActive} className="gap-2">
                          <Link to={href}>
                            <span className="shrink-0 font-mono text-[11px] text-muted-foreground group-data-[collapsible=icon]:hidden">
                              {module.code}
                            </span>
                            <span className="min-w-0 flex-1">{module.title}</span>
                            {module.isExtended ? (
                              <Badge
                                variant="extended"
                                className="ml-auto shrink-0 group-data-[collapsible=icon]:hidden"
                              >
                                расш.
                              </Badge>
                            ) : null}
                          </Link>
                        </SidebarMenuButton>
                      </SidebarMenuItem>
                    )
                  })}
                </SidebarMenu>
              </SidebarPanel>
            </SidebarGroupContent>
          </SidebarGroup>
        )
      })}
    </>
  )
}