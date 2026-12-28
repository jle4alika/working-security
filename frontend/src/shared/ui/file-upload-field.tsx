import { useId } from 'react'

import { cn } from 'cn'
import { FieldDescription } from '@/shared/ui/field'
import { FilePicker } from '@/shared/ui/file-picker'
import { Label } from '@/shared/ui/label'
import { UserFacingError } from '@/shared/ui/user-facing-error'

/** Использование: `<FileUploadField label="Файл" file={file} onFileChange={setFile} accept=".pdf" hint="до 10 МБ" />`. */
export type FileUploadFieldProps = {
  id?: string
  label?: string
  accept?: string
  hint?: string
  disabled?: boolean
  file?: File | null
  /** Синоним `file` */
  value?: File | null
  onFileChange: (file: File | null) => void
  chooseLabel?: string
  changeLabel?: string
  /** Текст, если файл ещё не выбран */
  emptyHint?: string
  error?: unknown
  className?: string
  buttonSize?: React.ComponentProps<typeof FilePicker>['buttonSize']
  buttonVariant?: React.ComponentProps<typeof FilePicker>['buttonVariant']
  hideLabel?: boolean
  resetOnSelect?: boolean
}

export function FileUploadField({
  id: idProp,
  label,
  accept,
  hint,
  disabled,
  file: fileProp,
  value,
  onFileChange,
  chooseLabel = 'Выбрать файл',
  changeLabel = 'Заменить файл',
  emptyHint = 'Файл не выбран',
  error,
  className,
  buttonSize = 'default',
  buttonVariant = 'outline',
  hideLabel = false,
  resetOnSelect = false,
}: FileUploadFieldProps) {
  const generatedId = useId()
  const inputId = idProp ?? generatedId
  const file = fileProp ?? value ?? null

  return (
    <div className={cn('flex w-full flex-col gap-1.5', className)}>
      {label && !hideLabel ? <Label htmlFor={inputId}>{label}</Label> : null}
      <FilePicker
        id={inputId}
        accept={accept}
        disabled={disabled}
        value={file}
        buttonLabel={file ? changeLabel : chooseLabel}
        buttonSize={buttonSize}
        buttonVariant={buttonVariant}
        emptyHint={emptyHint}
        onFileChange={onFileChange}
        resetOnSelect={resetOnSelect}
        aria-label={label ?? chooseLabel}
      />
      {hint ? <FieldDescription>{hint}</FieldDescription> : null}
      {error != null && error !== false ? (
        <p className="text-sm text-destructive">
          <UserFacingError error={error} fallback="Не удалось обработать файл." />
        </p>
      ) : null}
    </div>
  )
}