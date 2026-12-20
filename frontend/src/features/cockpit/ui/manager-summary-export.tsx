import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'

import { exportCockpitSummaryWord, shareCockpit } from '@/entities/cockpit'
import { ApiError } from '@/shared/api/client'
import { downloadOrgFile } from '@/shared/api/file-download'
import { ROUTES } from '@/shared/config/routes'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'

function sharePageUrl(publicUrl: string): string | null {
  if (!publicUrl.trim()) return null
  const parts = publicUrl.split('/').filter(Boolean)
  const token = parts[parts.length - 1] ?? ''
  if (!token) return null
  return `${window.location.origin}${ROUTES.publicCockpit(token)}`
}

type ManagerSummaryExportProps = {
  orgId: string
}

/** Краткая Word-сводка пульта и публичная ссылка руководителю. */
export function ManagerSummaryExport({ orgId }: ManagerSummaryExportProps) {
  const [shareLink, setShareLink] = useState<string | null>(null)
  const [shareExpiresAt, setShareExpiresAt] = useState<string | null>(null)

  const exportMutation = useMutation({
    mutationFn: () => exportCockpitSummaryWord(),
    onSuccess: async (file) => {
      await downloadOrgFile(file.download_path, 'svodka-pulta.docx')
    },
  })

  const shareMutation = useMutation({
    mutationFn: () => shareCockpit(orgId),
    onSuccess: (body) => {
      setShareLink(sharePageUrl(body.public_url) ?? body.public_url)
      setShareExpiresAt(body.expires_at)
    },
  })

  return (
    <div className="flex flex-col gap-4">
      <Alert>
        <AlertTitle>Отчёт руководителю</AlertTitle>
        <AlertDescription>
          Краткая Word-сводка собирается из текущих показателей пульта. Это не полный макет
          приложения Б. Публичная ссылка открывает снимок радара и ленты выбранной организации без
          входа в систему.
        </AlertDescription>
      </Alert>
      <div className="flex flex-wrap gap-2">
        <Button
          type="button"
          disabled={exportMutation.isPending}
          onClick={() => exportMutation.mutate()}
        >
          {exportMutation.isPending ? 'Формируется Word…' : 'Скачать Word'}
        </Button>
        <Button
          type="button"
          variant="outline"
          disabled={!orgId || shareMutation.isPending}
          onClick={() => shareMutation.mutate()}
        >
          {shareMutation.isPending ? 'Формируется ссылка…' : 'Ссылка руководителю'}
        </Button>
      </div>
      {shareLink ? (
        <Alert>
          <AlertTitle>Публичная ссылка</AlertTitle>
          <AlertDescription className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <span className="flex flex-col gap-1">
              <span className="break-all text-sm">{shareLink}</span>
              {shareExpiresAt ? (
                <span className="text-sm text-muted-foreground">Действует до {shareExpiresAt}</span>
              ) : null}
            </span>
            <Button
              type="button"
              size="sm"
              variant="secondary"
              onClick={() => void navigator.clipboard.writeText(shareLink)}
            >
              Копировать
            </Button>
          </AlertDescription>
        </Alert>
      ) : null}
      {exportMutation.isError ? (
        <p className="text-sm text-destructive">
          {exportMutation.error instanceof ApiError
            ? exportMutation.error.message
            : 'Не удалось сформировать Word.'}
        </p>
      ) : null}
      {shareMutation.isError ? (
        <p className="text-sm text-destructive">
          {shareMutation.error instanceof ApiError
            ? shareMutation.error.message
            : 'Не удалось сформировать ссылку.'}
        </p>
      ) : null}
    </div>
  )
}
