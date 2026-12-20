import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { cn } from '@/shared/lib/utils'
import { MODULE_GROUPS, modulesByGroup, type ModuleDefinition } from '@/shared/config/modules'
import { Badge } from '@/shared/ui/badge'
import { Card, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { SectionHeading, vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'

function ModuleCard({ module }: { module: ModuleDefinition }) {
  return (
    <Link to={ROUTES.feature(module.slug)} className="group block h-full rounded-xl focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
      <Card
        className={cn(
          'h-full min-h-28 shadow-elevated transition-transform duration-200 motion-safe:group-hover:-translate-y-0.5',
          module.isExtended && 'border-extended/40 bg-extended/10',
        )}
      >
        <CardHeader className="gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <CardTitle className="transition-colors group-hover:text-primary">{module.title}</CardTitle>
            {module.isExtended ? <Badge variant="extended">Расширенный</Badge> : null}
          </div>
          <CardDescription>{module.code}</CardDescription>
        </CardHeader>
      </Card>
    </Link>
  )
}

export function ModuleCatalogSection() {
  const groups = [...MODULE_GROUPS].sort((a, b) => a.order - b.order)

  return (
    <section id="modules" className={cn(vitrinaSectionClass, 'scroll-mt-24')}>
      <SectionHeading
        eyebrow="Каталог"
        title="Каталог разделов"
        description="21 модуль в пяти группах. Нажмите на карточку, чтобы открыть описание раздела."
      />
      <div className="flex flex-col gap-12">
        {groups.map((group) => {
          const modules = modulesByGroup(group.key)
          const extended = group.key === 'extended'
          return (
            <div
              key={group.key}
              className={cn(
                'flex flex-col gap-4',
                extended && 'rounded-2xl border border-extended/35 bg-extended/10 p-4 md:p-6',
              )}
            >
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <h3 className={cn('text-lg font-semibold', extended && 'text-extended')}>{group.title}</h3>
                <p className="text-sm text-muted-foreground">{modules.length} в группе</p>
              </div>
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {modules.map((module) => (
                  <ModuleCard key={module.code} module={module} />
                ))}
              </div>
            </div>
          )
        })}
      </div>
    </section>
  )
}
