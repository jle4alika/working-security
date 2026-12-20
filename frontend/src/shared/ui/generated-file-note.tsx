import type { ReactNode } from 'react'

type GeneratedFileNoteProps = {
  children?: ReactNode
}

/** Честное пояснение: сервер отдаёт краткий файл, не макет приложения Б. */
export function GeneratedFileNote({ children }: GeneratedFileNoteProps) {
  return (
    <p className="max-w-prose text-sm leading-relaxed text-muted-foreground">
      {children ??
        'Файл Word или Excel с сервера — краткая выгрузка. Это не полный макет документа из приложения Б.'}
    </p>
  )
}
