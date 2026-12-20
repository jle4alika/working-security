import { Link, useLocation } from 'react-router-dom'

import { cabinetModulePath } from '@/shared/config/module-routes'
import {
  MODULE_GROUPS,
  type ModuleCode,
  modulesByGroup,
} from '@/shared/config/modules'
import { Badge } from '@/shared/ui/badge'
import {
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '@/shared/ui/sidebar'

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
        return (
          <SidebarGroup key={group.key}>
            <SidebarGroupLabel className={group.key === 'extended' ? 'text-extended' : undefined}>
              {group.title}
            </SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarMenu>
                {modules.map((module) => {
                  const href = cabinetModulePath(orgId, module.code as ModuleCode)
                  const isActive = location.pathname === href || location.pathname.startsWith(`${href}/`)
                  return (
                    <SidebarMenuItem key={module.code}>
                      <SidebarMenuButton asChild isActive={isActive}>
                        <Link to={href}>
                          <span>{module.title}</span>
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
            </SidebarGroupContent>
          </SidebarGroup>
        )
      })}
    </>
  )
}