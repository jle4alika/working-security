import { cn } from '@/shared/lib/utils'

type SectionHeadingProps = {
  eyebrow?: string
  title: string
  description?: string
  align?: 'start' | 'center'
  className?: string
}

export function SectionHeading({
  eyebrow,
  title,
  description,
  align = 'start',
  className,
}: SectionHeadingProps) {
  return (
    <div
      className={cn(
        'flex max-w-2xl flex-col gap-2',
        align === 'center' && 'mx-auto items-center text-center',
        className,
      )}
    >
      {eyebrow ? <p className="text-sm font-medium text-primary">{eyebrow}</p> : null}
      <h2 className="text-2xl font-semibold tracking-tight md:text-3xl">{title}</h2>
      {description ? <p className="text-sm leading-relaxed text-muted-foreground md:text-base">{description}</p> : null}
    </div>
  )
}

export const vitrinaSectionClass =
  'mx-auto flex w-full max-w-7xl flex-col gap-8 px-4 py-16 md:px-8 md:py-20'
