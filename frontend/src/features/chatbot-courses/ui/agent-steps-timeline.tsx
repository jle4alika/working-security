import { useEffect, useState } from 'react'

export type AgentStepView = {
  code: string
  label: string
  status: string
  detail?: string
}

const PENDING_STEPS: AgentStepView[] = [
  { code: 'think', label: 'Думает', status: 'running' },
  { code: 'retrieve_rag', label: 'Ищет в базе знаний', status: 'pending' },
  { code: 'search_web', label: 'Ищет в интернете', status: 'pending' },
  { code: 'generate', label: 'Готовит ответ', status: 'pending' },
]

function statusLabel(status: string): string {
  if (status === 'running') return 'сейчас'
  if (status === 'done') return 'готово'
  if (status === 'empty') return 'пусто'
  if (status === 'skipped') return 'пропуск'
  return 'ожидание'
}

type Props = {
  pending?: boolean
  steps?: AgentStepView[]
}

export function AgentStepsTimeline({ pending = false, steps }: Props) {
  const [tick, setTick] = useState(0)

  useEffect(() => {
    if (!pending) return
    const timer = window.setInterval(() => {
      setTick((value) => (value + 1) % PENDING_STEPS.length)
    }, 700)
    return () => window.clearInterval(timer)
  }, [pending])

  const visible = pending
    ? PENDING_STEPS.map((step, index) => ({
        ...step,
        status: index < tick ? 'done' : index === tick ? 'running' : 'pending',
      }))
    : (steps ?? [])

  if (!pending && visible.length === 0) return null

  return (
    <ol className="flex flex-col gap-1 rounded-md border bg-muted/40 px-3 py-2 text-xs">
      {visible.map((step) => (
        <li key={step.code} className="flex items-start justify-between gap-2">
          <span>
            <span className="font-medium">{step.label}</span>
            {step.detail ? <span className="text-muted-foreground"> — {step.detail}</span> : null}
          </span>
          <span className="shrink-0 text-muted-foreground">{statusLabel(step.status)}</span>
        </li>
      ))}
    </ol>
  )
}
