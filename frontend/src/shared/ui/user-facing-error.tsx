import { InfoIcon } from 'lucide-react'

import { errorSupportDetails, readableError } from '@/shared/lib/ru-labels'
import { ApiError } from '@/shared/api/client'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/shared/ui/tooltip'
import { cn } from 'cn'

type ErrorSupportHintProps = {
  details: string
  className?: string
}

export function ErrorSupportHint({ details, className }: ErrorSupportHintProps) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <button
          type="button"
          className={cn(
            'inline-flex size-6 shrink-0 items-center justify-center rounded-md text-muted-foreground transition-colors hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
            className,
          )}
          aria-label="Подробности для поддержки"
        >
          <InfoIcon className="size-4" aria-hidden />
        </button>
      </TooltipTrigger>
      <TooltipContent side="top" className="max-w-sm whitespace-pre-wrap text-left">
        {details}
      </TooltipContent>
    </Tooltip>
  )
}

type UserFacingErrorProps = {
  error: unknown
  fallback: string
  className?: string
}

function normalizeError(error: unknown): unknown {
  if (typeof error === 'string' && error.trim()) {
    return new Error(error.trim())
  }
  return error
}

export function UserFacingError({ error, fallback, className }: UserFacingErrorProps) {
  const normalized = normalizeError(error)
  if (normalized == null || normalized === false) return <span className={className}>{fallback}</span>

  const message = readableError(normalized, fallback)
  const details = errorSupportDetails(normalized)
  const showHint =
    Boolean(details) &&
    (normalized instanceof ApiError ||
      (details !== message && !hasOnlyFriendlyCyrillic(details ?? '')))

  return (
    <span className={cn('inline-flex items-center gap-1', className)}>
      <span>{message}</span>
      {showHint && details ? <ErrorSupportHint details={details} /> : null}
    </span>
  )
}

function hasOnlyFriendlyCyrillic(text: string): boolean {
  return /[А-Яа-яЁё]/.test(text) && !/(HTTP|GET |POST |\/api\/|IndexedDB|fetch)/i.test(text)
}