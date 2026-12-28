import type { ReactNode } from 'react'

type GeneratedFileNoteProps = {
  children?: ReactNode
}

/** Краткое пояснение о формате сгенерированного файла (не полный нормативный макет). */
export function GeneratedFileNote({ children }: GeneratedFileNoteProps) {
  return (
    <p className="max-w-prose text-sm leading-relaxed text-muted-foreground">
      {children ??
        'Файл Word или Excel — краткая выгрузка по данным кабинета. Это не полный макет документа из приложения Б.'}
    </p>
  )
}
