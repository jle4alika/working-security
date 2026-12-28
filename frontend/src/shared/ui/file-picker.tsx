import * as React from 'react'
import { UploadIcon } from 'lucide-react'
import { cn } from 'cn'

import { Button } from '@/shared/ui/button'

/** Использование: `<FilePicker value={file} onFileChange={setFile} buttonLabel="Выбрать файл" emptyHint="Файл не выбран" />`. */
type FilePickerHandlers =
  | { onFileChange: (file: File | null) => void; onValueChange?: (file: File | null) => void; onFileSelected?: (file: File) => void }
  | { onValueChange: (file: File | null) => void; onFileChange?: (file: File | null) => void; onFileSelected?: (file: File) => void }
  | { onFileSelected: (file: File) => void; onFileChange?: (file: File | null) => void; onValueChange?: (file: File | null) => void }

export type FilePickerProps = {
  id?: string
  accept?: string
  disabled?: boolean
  className?: string
  value?: File | null
  buttonLabel?: string
  buttonSize?: React.ComponentProps<typeof Button>['size']
  buttonVariant?: React.ComponentProps<typeof Button>['variant']
  /** Подпись, когда файл ещё не выбран */
  emptyHint?: string
  /** Синоним emptyHint (админ-страницы) */
  emptyLabel?: string
  'aria-label'?: string
  /** Сбросить значение input после выбора (удобно для мгновенной загрузки). */
  resetOnSelect?: boolean
} & FilePickerHandlers

export function FilePicker({
  id,
  accept,
  disabled,
  className,
  value = null,
  buttonLabel = 'Выбрать файл',
  buttonSize = 'default',
  buttonVariant = 'outline',
  emptyHint,
  emptyLabel,
  'aria-label': ariaLabel,
  onFileChange,
  onValueChange,
  onFileSelected,
  resetOnSelect = false,
}: FilePickerProps) {
  const inputRef = React.useRef<HTMLInputElement>(null)
  const placeholder = emptyHint ?? emptyLabel ?? 'Файл не выбран'
  const displayName = value?.name ?? placeholder

  const emitChange = (file: File | null) => {
    onFileChange?.(file)
    onValueChange?.(file)
    if (file) {
      onFileSelected?.(file)
    }
  }

  return (
    <div className={cn('flex flex-col gap-2', className)}>
      <input
        ref={inputRef}
        id={id}
        type="file"
        accept={accept}
        disabled={disabled}
        aria-label={ariaLabel ?? buttonLabel}
        className="sr-only"
        onChange={(event) => {
          const file = event.target.files?.[0] ?? null
          emitChange(file)
          if (resetOnSelect) {
            event.target.value = ''
          }
        }}
      />
      <div className="flex flex-wrap items-center gap-2">
        <Button
          type="button"
          size={buttonSize}
          variant={buttonVariant}
          disabled={disabled}
          onClick={() => inputRef.current?.click()}
        >
          <UploadIcon data-icon="inline-start" />
          {buttonLabel}
        </Button>
        <span
          className={cn(
            'min-w-0 max-w-full truncate text-sm',
            value ? 'text-foreground' : 'text-muted-foreground',
          )}
          title={value?.name ?? undefined}
        >
          {displayName}
        </span>
      </div>
    </div>
  )
}