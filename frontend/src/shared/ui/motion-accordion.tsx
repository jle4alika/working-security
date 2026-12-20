import { AnimatePresence, motion, useReducedMotion } from 'framer-motion'
import { ChevronDownIcon } from 'lucide-react'
import { useId, useState, type ReactNode } from 'react'

import { cn } from '@/shared/lib/utils'

export type MotionAccordionEntry = {
  value: string
  trigger: ReactNode
  content: ReactNode
}

type MotionAccordionProps = {
  items: MotionAccordionEntry[]
  className?: string
}

function MotionAccordionRow({
  item,
  open,
  onToggle,
}: {
  item: MotionAccordionEntry
  open: boolean
  onToggle: () => void
}) {
  const reduce = useReducedMotion() === true
  const reactId = useId()
  const panelId = `${reactId}-panel`
  const buttonId = `${reactId}-button`

  return (
    <div className="border-b border-border last:border-b-0">
      <h3>
        <button
          id={buttonId}
          type="button"
          className="flex w-full items-center justify-between gap-4 px-4 py-4 text-left text-sm font-medium transition-colors hover:bg-muted/70 focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
          aria-expanded={open}
          aria-controls={panelId}
          onClick={onToggle}
        >
          <span>{item.trigger}</span>
          <ChevronDownIcon
            className={cn(
              'size-4 shrink-0 text-muted-foreground transition-transform motion-safe:duration-200',
              open && 'rotate-180',
            )}
          />
        </button>
      </h3>
      <AnimatePresence initial={false}>
        {open ? (
          <motion.div
            id={panelId}
            role="region"
            aria-labelledby={buttonId}
            key="panel"
            initial={reduce ? false : { height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={reduce ? { height: 'auto', opacity: 0 } : { height: 0, opacity: 0 }}
            transition={{ duration: reduce ? 0 : 0.26, ease: 'easeOut' }}
            className="overflow-hidden"
          >
            <div className="px-4 pb-4">{item.content}</div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  )
}

/** Аккордеон с анимацией высоты. Один открытый пункт. */
export function MotionAccordion({ items, className }: MotionAccordionProps) {
  const [openValue, setOpenValue] = useState<string | null>(null)

  return (
    <div className={cn('overflow-hidden rounded-xl bg-card shadow-elevated ring-1 ring-foreground/10', className)}>
      {items.map((item) => (
        <MotionAccordionRow
          key={item.value}
          item={item}
          open={openValue === item.value}
          onToggle={() => setOpenValue((current) => (current === item.value ? null : item.value))}
        />
      ))}
    </div>
  )
}
