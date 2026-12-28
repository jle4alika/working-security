import { useState } from 'react'

import type {
  ReferenceImportApplyResult,
  ReferenceImportJob,
  ReferenceImportKind,
  ReferenceImportValidateResult,
} from '@/entities/admin'
import { useAdminReferenceImports } from '@/features/admin/hooks/use-admin-reference-imports'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { WriteForbiddenAlert } from '@/features/admin/ui/write-forbidden-alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { FilePicker } from '@/shared/ui/file-picker'
import { Input } from '@/shared/ui/input'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'

const KIND_OPTIONS: { value: ReferenceImportKind; label: string }[] = [
  { value: 'appendix_g_employees', label: 'Приложение Г: работники' },
  { value: 'appendix_g_exam_questions', label: 'Приложение Г: вопросы экзамена' },
  { value: 'appendix_g_training_programs', label: 'Приложение Г: программы обучения' },
  { value: 'appendix_g_medical_factors', label: 'Приложение Г: медфакторы' },
  { value: 'appendix_g_ppe_etn', label: 'Приложение Г: нормы СИЗ' },
  { value: 'appendix_b_forms_manifest', label: 'Приложение Б: манифест форм' },
]

function isApplyResult(
  value: ReferenceImportApplyResult | ReferenceImportValidateResult,
): value is ReferenceImportApplyResult {
  return 'job_id' in value
}

function committedFlag(stats: Record<string, unknown> | undefined): string {
  if (!stats || !('committed_to_target' in stats)) return '—'
  return stats.committed_to_target === true ? 'да' : 'нет'
}

function ReportBlock({
  title,
  report,
}: {
  title: string
  report: ReferenceImportValidateResult | ReferenceImportApplyResult
}) {
  return (
    <div className="flex flex-col gap-2 rounded-lg border p-3 text-sm">
      <p className="font-medium">{title}</p>
      <p>
        Проверка:{' '}
        <Badge variant={report.valid ? 'secondary' : 'outline'}>
          {report.valid ? 'без ошибок' : 'есть ошибки'}
        </Badge>
      </p>
      {isApplyResult(report) ? (
        <p>
          Задание {report.job_id}: статус {report.status}
        </p>
      ) : null}
      {report.errors.length > 0 ? (
        <ul className="text-muted-foreground list-disc pl-5">
          {report.errors.map((error, index) => (
            <li key={`${error.field ?? 'err'}-${index}`}>
              {error.row != null ? `строка ${error.row}: ` : ''}
              {error.field ? `${error.field} — ` : ''}
              {error.message}
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}

function JobBlock({ job }: { job: ReferenceImportJob }) {
  return (
    <div className="flex flex-col gap-2 rounded-lg border p-3 text-sm">
      <p className="font-medium">Задание {job.id}</p>
      <p>
        Статус: <Badge variant="outline">{job.status}</Badge>
      </p>
      <p>Тип: {job.kind}</p>
      <p>Редакция: {job.edition_id ?? '—'}</p>
      <p>Запись в целевые таблицы: {committedFlag(job.stats)}</p>
      {typeof job.stats.note === 'string' ? (
        <p className="text-muted-foreground">{job.stats.note}</p>
      ) : null}
      <p>Завершено: {job.finished_at ?? '—'}</p>
    </div>
  )
}

export function AdminReferenceImportsPage() {
  const { data: user } = useCurrentUser()
  const canWrite = Boolean(user?.is_superuser)

  const [kind, setKind] = useState<ReferenceImportKind>('appendix_g_employees')
  const [file, setFile] = useState<File | null>(null)
  const [editionCode, setEditionCode] = useState('')
  const [editionVersion, setEditionVersion] = useState('')
  const [jobIdInput, setJobIdInput] = useState('')
  const [jobId, setJobId] = useState('')
  const [lastReport, setLastReport] = useState<
    ReferenceImportValidateResult | ReferenceImportApplyResult | null
  >(null)

  const { jobQuery, validate, apply } = useAdminReferenceImports(jobId)

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Импорт справочников</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Проверка и применение пакетов приложений Б/Г. Apply создаёт задание и сохраняет
          `committed_to_target: false`, пока нет схем заказчика.
        </p>
      </div>

      {canWrite ? (
        <Card>
          <CardHeader>
            <CardTitle>Файл импорта</CardTitle>
            <CardDescription>
              Validate проверяет без записи. Apply создаёт job. Целевые нормативные таблицы не
              заполняются.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <FieldGroup className="grid gap-4 md:grid-cols-2">
              <Field>
                <FieldLabel htmlFor="ri-kind">Тип пакета</FieldLabel>
                <Select
                  value={kind}
                  onValueChange={(next) => setKind(next as ReferenceImportKind)}
                >
                  <SelectTrigger id="ri-kind" className="w-full">
                    <SelectValue placeholder="Выберите тип пакета" />
                  </SelectTrigger>
                  <SelectContent>
                    {KIND_OPTIONS.map((option) => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </Field>
              <Field>
                <FieldLabel htmlFor="ri-file">Файл</FieldLabel>
                <FilePicker
                  id="ri-file"
                  accept=".json,.xlsx,.zip,application/json"
                  value={file}
                  onFileChange={setFile}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="ri-edition-code">Код редакции</FieldLabel>
                <Input
                  id="ri-edition-code"
                  value={editionCode}
                  onChange={(event) => setEditionCode(event.target.value)}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="ri-edition-version">Версия редакции</FieldLabel>
                <Input
                  id="ri-edition-version"
                  value={editionVersion}
                  onChange={(event) => setEditionVersion(event.target.value)}
                />
              </Field>
            </FieldGroup>
            <div className="flex flex-wrap gap-2">
              <Button
                type="button"
                variant="outline"
                disabled={!file || validate.isPending}
                onClick={() => {
                  if (!file) return
                  validate.mutate(
                    { kind, file, editionCode, editionVersion },
                    { onSuccess: (result) => setLastReport(result) },
                  )
                }}
              >
                Проверить
              </Button>
              <Button
                type="button"
                disabled={!file || apply.isPending}
                onClick={() => {
                  if (!file) return
                  apply.mutate(
                    { kind, file, editionCode, editionVersion, dryRun: false },
                    {
                      onSuccess: (result) => {
                        setLastReport(result)
                        if (isApplyResult(result)) {
                          setJobIdInput(result.job_id)
                          setJobId(result.job_id)
                        }
                      },
                    },
                  )
                }}
              >
                Применить
              </Button>
              <Button
                type="button"
                variant="secondary"
                disabled={!file || apply.isPending}
                onClick={() => {
                  if (!file) return
                  apply.mutate(
                    { kind, file, editionCode, editionVersion, dryRun: true },
                    { onSuccess: (result) => setLastReport(result) },
                  )
                }}
              >
                Пробный прогон
              </Button>
            </div>
            {lastReport ? <ReportBlock title="Результат последней операции" report={lastReport} /> : null}
          </CardContent>
        </Card>
      ) : (
        <WriteForbiddenAlert message="Проверка и применение импорта доступны суперпользователю. Статус задания можно запросить ниже." />
      )}

      <Card>
        <CardHeader>
          <CardTitle>Статус задания</CardTitle>
          <CardDescription>Статус фоновой задачи импорта обновляется автоматически по выбранному идентификатору.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="flex flex-col gap-3 md:flex-row"
            onSubmit={(event) => {
              event.preventDefault()
              setJobId(jobIdInput.trim())
            }}
          >
            <Input
              value={jobIdInput}
              onChange={(event) => setJobIdInput(event.target.value)}
              placeholder="UUID задания"
              aria-label="Идентификатор задания импорта"
            />
            <Button type="submit" className="w-fit">
              Показать статус
            </Button>
          </form>
          {jobQuery.isError ? (
            <Alert variant="destructive">
              <AlertTitle>Не удалось получить задание</AlertTitle>
              <AlertDescription>
                <UserFacingError error={jobQuery.error} fallback="Не удалось получить статус задачи. Повторите позже." />
              </AlertDescription>
            </Alert>
          ) : null}
          {jobQuery.data ? <JobBlock job={jobQuery.data} /> : null}
        </CardContent>
      </Card>
    </div>
  )
}
