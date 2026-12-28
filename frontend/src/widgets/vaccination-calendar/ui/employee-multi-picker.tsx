import { useMemo, useState } from 'react'

import { cn } from '@/shared/lib/utils'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

export type EmployeeMultiPickerOption = {
  id: string
  full_name: string
}

type EmployeeMultiPickerProps = {
  id?: string
  employees: EmployeeMultiPickerOption[]
  selectedIds: string[]
  onChange: (ids: string[]) => void
  disabled?: boolean
  className?: string
}

export function EmployeeMultiPicker({
  id,
  employees,
  selectedIds,
  onChange,
  disabled,
  className,
}: EmployeeMultiPickerProps) {
  const [query, setQuery] = useState('')
  const selectedSet = useMemo(() => new Set(selectedIds), [selectedIds])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return employees
    return employees.filter((e) => e.full_name.toLowerCase().includes(q))
  }, [employees, query])

  const toggle = (employeeId: string, checked: boolean) => {
    if (checked) {
      if (selectedSet.has(employeeId)) return
      onChange([...selectedIds, employeeId])
      return
    }
    onChange(selectedIds.filter((x) => x !== employeeId))
  }

  const selectFiltered = () => {
    const merged = new Set(selectedIds)
    for (const e of filtered) merged.add(e.id)
    onChange([...merged])
  }

  const clearFiltered = () => {
    const filteredIds = new Set(filtered.map((e) => e.id))
    onChange(selectedIds.filter((x) => !filteredIds.has(x)))
  }

  const listId = id ? `${id}-list` : undefined

  return (
    <div className={cn('flex flex-col gap-2', className)}>
      <div className="flex flex-col gap-1">
        <Label htmlFor={id ? `${id}-search` : undefined}>Поиск по ФИО</Label>
        <Input
          id={id ? `${id}-search` : undefined}
          type="search"
          value={query}
          disabled={disabled}
          placeholder="Начните вводить фамилию или имя…"
          onChange={(e) => setQuery(e.target.value)}
          autoComplete="off"
        />
      </div>
      <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
        <span className="text-muted-foreground">
          Выбрано: {selectedIds.length}
          {employees.length > 0 ? ` из ${employees.length}` : ''}
        </span>
        <div className="flex flex-wrap gap-2">
          <Button
            type="button"
            size="sm"
            variant="outline"
            disabled={disabled || filtered.length === 0}
            onClick={selectFiltered}
          >
            {query.trim() ? 'Выбрать по фильтру' : 'Выбрать всех'}
          </Button>
          <Button
            type="button"
            size="sm"
            variant="ghost"
            disabled={disabled || filtered.length === 0}
            onClick={clearFiltered}
          >
            {query.trim() ? 'Снять по фильтру' : 'Снять выбор'}
          </Button>
        </div>
      </div>
      <div
        id={listId}
        role="group"
        aria-label="Список работников"
        className={cn(
          'border-input max-h-56 overflow-y-auto rounded-lg border bg-background',
          disabled && 'pointer-events-none opacity-60',
        )}
      >
        {employees.length === 0 ? (
          <p className="text-muted-foreground px-3 py-4 text-sm">
            В реестре нет работников. Добавьте их в модуле M05.
          </p>
        ) : filtered.length === 0 ? (
          <p className="text-muted-foreground px-3 py-4 text-sm">Никого не найдено. Измените запрос поиска.</p>
        ) : (
          <ul className="divide-y divide-border">
            {filtered.map((employee) => {
              const checkboxId = id ? `${id}-${employee.id}` : `emp-${employee.id}`
              const checked = selectedSet.has(employee.id)
              return (
                <li key={employee.id}>
                  <label
                    htmlFor={checkboxId}
                    className="hover:bg-muted/50 flex cursor-pointer items-center gap-3 px-3 py-2.5 text-sm"
                  >
                    <Checkbox
                      id={checkboxId}
                      checked={checked}
                      onCheckedChange={(value) => toggle(employee.id, value === true)}
                      disabled={disabled}
                    />
                    <span className="min-w-0 flex-1 leading-snug">{employee.full_name}</span>
                  </label>
                </li>
              )
            })}
          </ul>
        )}
      </div>
    </div>
  )
}