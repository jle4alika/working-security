import type { ReactNode } from 'react'

type ModulePageHeaderProps = {
  title: string
  description?: string
  actions?: ReactNode
}

export function ModulePageHeader({ title, description, actions }: ModulePageHeaderProps) {
  return (
    <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
      <div className="flex flex-col gap-1">
        <h1 className="text-xl font-semibold tracking-tight">{title}</h1>
        {description ? <p className="text-sm text-muted-foreground">{description}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap gap-2">{actions}</div> : null}
    </div>
  )
}