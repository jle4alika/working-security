import { cn } from '@/shared/lib/utils'
import { Badge } from '@/shared/ui/badge'

export type SelectableCardOption = {
  value: string
  title: string
  description?: string
  extended?: boolean
}

type SelectableCardGridProps = {
  value: string
  onValueChange: (value: string) => void
  options: readonly SelectableCardOption[]
  'aria-label': string
  columns?: 1 | 2 | 3
  compact?: boolean
  className?: string
}

const columnClass: Record<NonNullable<SelectableCardGridProps['columns']>, string> = {
  1: 'grid-cols-1',
  2: 'grid-cols-1 sm:grid-cols-2',
  3: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3',
}

export function SelectableCardGrid({
  value,
  onValueChange,
  options,
  'aria-label': ariaLabel,
  columns = 2,
  compact = false,
  className,
}: SelectableCardGridProps) {
  return (
    <div
      role="radiogroup"
      aria-label={ariaLabel}
      className={cn('grid gap-3', columnClass[columns], className)}
    >
      {options.map((option) => {
        const selected = value === option.value
        return (
          <button
            key={option.value}
            type="button"
            role="radio"
            aria-checked={selected}
            onClick={() => onValueChange(option.value)}
            className={cn(
              'flex w-full flex-col rounded-xl border-2 text-left shadow-sm transition-[border-color,background-color,box-shadow] outline-none',
              'border-border bg-card hover:border-primary/45 hover:bg-muted/40',
              'focus-visible:ring-3 focus-visible:ring-ring/50',
              'dark:border-border dark:bg-card dark:hover:bg-muted/25',
              compact ? 'gap-0.5 p-3' : 'gap-1.5 p-4',
              option.extended && !selected && 'border-extended/35 bg-extended/5 dark:bg-extended/10',
              selected &&
                'border-primary bg-primary/5 shadow-md ring-2 ring-primary/25 dark:bg-primary/10 dark:ring-primary/30',
              selected && option.extended && 'border-extended ring-extended/30',
            )}
          >
            <div className="flex w-full flex-wrap items-center gap-2">
              {option.description ? (
                <span className="text-xs font-semibold tracking-wide text-muted-foreground">
                  {option.description}
                </span>
              ) : null}
              {option.extended ? <Badge variant="extended">Расширенный</Badge> : null}
            </div>
            <span className={cn('font-semibold leading-snug text-foreground', compact ? 'text-sm' : 'text-base')}>
              {option.title}
            </span>
          </button>
        )
      })}
    </div>
  )
}