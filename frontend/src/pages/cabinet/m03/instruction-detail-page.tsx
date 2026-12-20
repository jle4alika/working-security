import { useState } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { formatIsoDate, instructionWorkflowLabel, useInstructionDetail } from '@/features/instruction'
import { ModuleScreenState } from '@/features/module-screen'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function InstructionDetailPage() {
  const { orgId: orgIdParam, projectId } = useParams<{ orgId: string; projectId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [reviewDate, setReviewDate] = useState('')

  const { detailQuery, saveReview, publish, word, excel } = useInstructionDetail({
    orgId,
    projectId,
    reviewDate,
    setReviewDate,
  })

  if (!projectId) return null

  const published = detailQuery.data?.workflow_status === 'published'

  return (
    <ModuleScreenState
      orgId={orgId}
      title="Инструкция"
      isLoading={detailQuery.isLoading}
      isError={detailQuery.isError}
      error={detailQuery.error}
    >
      <Button variant="link" className="w-fit px-0" asChild>
        <Link to={ROUTES.cabinetModule(orgId, 'M03')}>← К списку</Link>
      </Button>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">{detailQuery.data?.title}</h1>
          <Badge variant="secondary">
            {instructionWorkflowLabel(detailQuery.data?.workflow_status)}
          </Badge>
          {formatIsoDate(detailQuery.data?.published_at) ? (
            <p className="text-sm text-muted-foreground">
              Опубликовано: {formatIsoDate(detailQuery.data?.published_at)}
            </p>
          ) : null}
        </div>
        <div className="flex max-w-sm flex-col items-start gap-2">
          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              variant="outline"
              disabled={published || publish.isPending}
              onClick={() => publish.mutate()}
            >
              Опубликовать
            </Button>
            <Button type="button" variant="outline" disabled={word.isPending} onClick={() => word.mutate()}>
              Скачать документ
            </Button>
            <Button type="button" variant="outline" disabled={excel.isPending} onClick={() => excel.mutate()}>
              Скачать таблицу
            </Button>
          </div>
          <GeneratedFileNote />
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Контроль пересмотра</CardTitle>
          <CardDescription>Напоминание о пересмотре инструкции (№ 772н).</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex flex-1 flex-col gap-2">
            <Label htmlFor="review-date">Дата следующего пересмотра</Label>
            <Input
              id="review-date"
              type="date"
              value={reviewDate}
              onChange={(event) => setReviewDate(event.target.value)}
            />
          </div>
          <Button
            type="button"
            disabled={!reviewDate || saveReview.isPending}
            onClick={() => saveReview.mutate()}
          >
            Сохранить
          </Button>
        </CardContent>
      </Card>
    </ModuleScreenState>
  )
}