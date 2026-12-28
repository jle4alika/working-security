import type * as React from 'react'

import { cn } from 'cn'

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'

const EMPTY_SENTINEL = '__empty__'

export type SelectOption = {
  value: string
  label: React.ReactNode
  disabled?: boolean
}

export type OptionsSelectProps = {
  id?: string
  value: string
  onValueChange: (value: string) => void
  options: SelectOption[]
  placeholder?: string
  disabled?: boolean
  className?: string
  triggerClassName?: string
  allowEmpty?: boolean
  emptyLabel?: string
  emptyDisabled?: boolean
  'aria-label'?: string
}

export function OptionsSelect({
  id,
  value,
  onValueChange,
  options,
  placeholder = 'Выберите…',
  disabled,
  className,
  triggerClassName,
  allowEmpty,
  emptyLabel,
  emptyDisabled,
  'aria-label': ariaLabel,
}: OptionsSelectProps) {
  const resolvedOptions = options.filter((option) => option.value !== '')
  const internalValue = allowEmpty && value === '' ? EMPTY_SENTINEL : value || undefined

  return (
    <Select
      value={internalValue}
      onValueChange={(next) => {
        if (allowEmpty && next === EMPTY_SENTINEL) {
          onValueChange('')
          return
        }
        onValueChange(next)
      }}
      disabled={disabled}
    >
      <SelectTrigger
        id={id}
        aria-label={ariaLabel}
        className={cn('h-10 w-full', triggerClassName, className)}
      >
        <SelectValue placeholder={placeholder} />
      </SelectTrigger>
      <SelectContent>
        {allowEmpty ? (
          <SelectItem value={EMPTY_SENTINEL} disabled={emptyDisabled}>
            {emptyLabel ?? placeholder}
          </SelectItem>
        ) : null}
        {resolvedOptions.map((option) => (
          <SelectItem
            key={option.value}
            value={option.value}
            disabled={option.disabled}
          >
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}