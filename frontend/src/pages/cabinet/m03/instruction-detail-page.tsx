import { useState } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import {
  formatIsoDate,
  instructionContentIsComplete,
  instructionWorkflowLabel,
  useInstructionDetail,
} from '@/features/instruction'
import { ModuleScreenState } from '@/features/module-screen'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function InstructionDetailPage() {
  const { orgId: orgIdParam, projectId } = useParams<{ orgId: string; projectId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [reviewDate, setReviewDate] = useState('')

  const { detailQuery, content, patchField, saveContent, saveReview, publish, word, excel } =
    useInstructionDetail({
      orgId,
      projectId,
      reviewDate,
      setReviewDate,
    })

  if (!projectId) return null

  const published = detailQuery.data?.workflow_status === 'published'
  const contentReady = instructionContentIsComplete(content)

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
              disabled={published || publish.isPending || !contentReady}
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

      {!contentReady && !published ? (
        <Alert>
          <AlertTitle>Заполните обязательные разделы</AlertTitle>
          <AlertDescription>
            Укажите должность, общие требования охраны труда и трудовые обязанности, затем нажмите
            «Сохранить текст». После этого можно выпустить документ или опубликовать инструкцию.
          </AlertDescription>
        </Alert>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle>Текст инструкции</CardTitle>
          <CardDescription>
            Разделы по Приказу № 772н. Сохраните черновик перед выпуском Word.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <FieldInput
              id="instr-profession"
              label="Должность"
              value={content.profession}
              disabled={published}
              onChange={(value) => patchField('profession', value)}
              placeholder="Слесарь-ремонтник"
            />
            <FieldInput
              id="instr-department"
              label="Подразделение"
              value={content.department}
              disabled={published}
              onChange={(value) => patchField('department', value)}
              placeholder="Цех № 1"
            />
          </div>
          <FieldInput
            id="instr-approver"
            label="Кто утверждает (ФИО, должность)"
            value={content.approver_name}
            disabled={published}
            onChange={(value) => patchField('approver_name', value)}
            placeholder="Директор Иванов И.И."
          />
          <FieldTextarea
            id="instr-general"
            label="Общие требования охраны труда"
            value={content.general_requirements}
            disabled={published}
            onChange={(value) => patchField('general_requirements', value)}
            rows={5}
          />
          <FieldTextarea
            id="instr-duties"
            label="Трудовые обязанности"
            value={content.duties}
            disabled={published}
            onChange={(value) => patchField('duties', value)}
            rows={6}
          />
          <FieldTextarea
            id="instr-hazards"
            label="Опасные и вредные производственные факторы"
            value={content.hazards}
            disabled={published}
            onChange={(value) => patchField('hazards', value)}
            rows={4}
          />
          <FieldTextarea
            id="instr-emergency"
            label="Действия при несчастном случае и чрезвычайных ситуациях"
            value={content.emergency_actions}
            disabled={published}
            onChange={(value) => patchField('emergency_actions', value)}
            rows={4}
          />
          <Button
            type="button"
            className="w-fit"
            disabled={published || saveContent.isPending}
            onClick={() => saveContent.mutate()}
          >
            Сохранить текст
          </Button>
        </CardContent>
      </Card>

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
              disabled={published}
              onChange={(event) => setReviewDate(event.target.value)}
            />
          </div>
          <Button
            type="button"
            disabled={published || !reviewDate || saveReview.isPending}
            onClick={() => saveReview.mutate()}
          >
            Сохранить дату
          </Button>
        </CardContent>
      </Card>
    </ModuleScreenState>
  )
}

type FieldInputProps = {
  id: string
  label: string
  value: string
  disabled?: boolean
  placeholder?: string
  onChange: (value: string) => void
}

function FieldInput({ id, label, value, disabled, placeholder, onChange }: FieldInputProps) {
  return (
    <div className="flex flex-col gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Input
        id={id}
        value={value}
        disabled={disabled}
        placeholder={placeholder}
        onChange={(event) => onChange(event.target.value)}
      />
    </div>
  )
}

type FieldTextareaProps = {
  id: string
  label: string
  value: string
  disabled?: boolean
  rows?: number
  onChange: (value: string) => void
}

function FieldTextarea({ id, label, value, disabled, rows = 4, onChange }: FieldTextareaProps) {
  return (
    <div className="flex flex-col gap-2">
      <Label htmlFor={id}>{label}</Label>
      <Textarea
        id={id}
        value={value}
        disabled={disabled}
        rows={rows}
        onChange={(event) => onChange(event.target.value)}
      />
    </div>
  )
}