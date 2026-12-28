import { cn } from 'cn'

import { Field, FieldDescription, FieldLabel } from '@/shared/ui/field'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'

/** Использование: `<FormSelect id="kind" label="Тип" value={kind} onValueChange={setKind} options={[{ value: 'a', label: 'А' }]} />`. */
export type FormSelectOption = {
  value: string
  label: string
  disabled?: boolean
}

export type FormSelectProps = {
  id: string
  label: string
  value?: string
  onValueChange: (value: string) => void
  options: FormSelectOption[]
  placeholder?: string
  hint?: string
  disabled?: boolean
  className?: string
  triggerClassName?: string
}

export function FormSelect({
  id,
  label,
  value,
  onValueChange,
  options,
  placeholder = 'Выберите…',
  hint,
  disabled = false,
  className,
  triggerClassName,
}: FormSelectProps) {
  return (
    <Field className={className}>
      <FieldLabel htmlFor={id}>{label}</FieldLabel>
      <Select value={value} onValueChange={onValueChange} disabled={disabled}>
        <SelectTrigger id={id} className={cn('h-10 w-full', triggerClassName)}>
          <SelectValue placeholder={placeholder} />
        </SelectTrigger>
        <SelectContent position="popper" className="w-[var(--radix-select-trigger-width)]">
          {options.map((option) => (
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
      {hint ? <FieldDescription>{hint}</FieldDescription> : null}
    </Field>
  )
}