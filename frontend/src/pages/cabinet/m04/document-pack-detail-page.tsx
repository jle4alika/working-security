import { useEffect, useState, type ChangeEvent } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import {
  asStringList,
  documentPackStatusLabel,
  emptyQuestionnaireFields,
  questionnaireFromUnknown,
  questionnaireGapLabel,
  sheetsFromFields,
  useDocumentPackDetail,
  type QuestionnaireFields,
} from '@/features/document-pack'
import { ModuleScreenState, queryErrorMessage } from '@/features/module-screen'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Label } from '@/shared/ui/label'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function DocumentPackDetailPage() {
  const { orgId: orgIdParam, runId } = useParams<{ orgId: string; runId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [fields, setFields] = useState<QuestionnaireFields>(emptyQuestionnaireFields)
  const [gaps, setGaps] = useState<string[]>([])
  const [includeReadme, setIncludeReadme] = useState(true)
  const [building, setBuilding] = useState(false)

  const { runQuery, deliverablesQuery, saveQuestionnaire, buildZip } = useDocumentPackDetail({
    orgId,
    runId,
    includeReadme,
    setGaps,
    setBuilding,
  })

  useEffect(() => {
    const questionnaire = runQuery.data?.payload?.questionnaire
    setFields(questionnaireFromUnknown(questionnaire))
  }, [runId, runQuery.data?.id])

  if (!runId) return null

  const payloadGaps = asStringList(runQuery.data?.payload?.gaps)
  const visibleGaps = gaps.length > 0 ? gaps : payloadGaps
  const sheets = sheetsFromFields(fields)

  const setText =
    (key: keyof QuestionnaireFields) => (event: ChangeEvent<HTMLInputElement>) => {
      setFields((current) => ({ ...current, [key]: event.target.value }))
    }

  return (
    <ModuleScreenState
      orgId={orgId}
      title="Сборка пакета"
      isLoading={runQuery.isLoading}
      isError={runQuery.isError}
      error={runQuery.error}
    >
      <Button variant="link" className="w-fit px-0" asChild>
        <Link to={ROUTES.cabinetModule(orgId, 'M04')}>← К списку</Link>
      </Button>
      <h1 className="text-2xl font-semibold tracking-tight">{runQuery.data?.title}</h1>
      <Badge variant="secondary">{documentPackStatusLabel(runQuery.data?.status)}</Badge>

      <Card>
        <CardHeader>
          <CardTitle>Состав пакета</CardTitle>
          <CardDescription>Разделы, которые войдут в архив.</CardDescription>
        </CardHeader>
        <CardContent>
          {deliverablesQuery.isLoading ? (
            <div className="flex flex-col gap-2" role="status" aria-busy="true">
              <Skeleton className="h-10 w-full rounded-lg" />
              <Skeleton className="h-10 w-full rounded-lg" />
              <Skeleton className="h-10 w-3/4 rounded-lg" />
            </div>
          ) : deliverablesQuery.isError ? (
            <p className="text-sm text-destructive">{queryErrorMessage(deliverablesQuery.error)}</p>
          ) : (deliverablesQuery.data?.length ?? 0) === 0 ? (
            <p className="text-sm text-muted-foreground">
              Список разделов пока пуст. Пакет всё равно можно собрать по анкете.
            </p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Раздел</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(deliverablesQuery.data ?? []).map((row) => (
                  <TableRow key={row.code}>
                    <TableCell>{row.title}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Анкета</CardTitle>
          <CardDescription>
            Организация, работники, ответственные и опасные работы. Сохранение создаёт новую сборку — так
            устроена отправка анкеты.
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor="org-name">Название организации</Label>
            <Input id="org-name" value={fields.orgName} onChange={setText('orgName')} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="inn">ИНН</Label>
            <Input id="inn" value={fields.inn} onChange={setText('inn')} />
          </div>
          <div className="flex flex-col gap-2 sm:col-span-2">
            <Label htmlFor="address">Адрес</Label>
            <Input id="address" value={fields.address} onChange={setText('address')} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="head-fio">ФИО руководителя</Label>
            <Input id="head-fio" value={fields.headFio} onChange={setText('headFio')} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="employee-count">Численность работников</Label>
            <Input id="employee-count" value={fields.employeeCount} onChange={setText('employeeCount')} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="ot-fio">ФИО специалиста по охране труда</Label>
            <Input id="ot-fio" value={fields.otSpecialistFio} onChange={setText('otSpecialistFio')} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="ot-position">Должность специалиста по охране труда</Label>
            <Input
              id="ot-position"
              value={fields.otSpecialistPosition}
              onChange={setText('otSpecialistPosition')}
            />
          </div>
          <div className="flex items-center gap-2 sm:col-span-2">
            <Checkbox
              id="dangerous-works"
              checked={fields.dangerousWorks}
              onCheckedChange={(checked) =>
                setFields((current) => ({ ...current, dangerousWorks: checked === true }))
              }
            />
            <Label htmlFor="dangerous-works">Есть опасные работы по перечню 776н</Label>
          </div>
          <Button
            type="button"
            variant="secondary"
            className="w-fit"
            disabled={saveQuestionnaire.isPending}
            onClick={() => saveQuestionnaire.mutate(sheets)}
          >
            Сохранить анкету
          </Button>
        </CardContent>
      </Card>

      {visibleGaps.length > 0 ? (
        <Alert>
          <AlertTitle>Пробелы в анкете</AlertTitle>
          <AlertDescription>
            <ul className="list-disc pl-5 text-sm">
              {visibleGaps.map((gap) => (
                <li key={gap}>{questionnaireGapLabel(gap)}</li>
              ))}
            </ul>
          </AlertDescription>
        </Alert>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle>Сборка архива ZIP</CardTitle>
          <CardDescription>Сборка может занять минуту. Когда архив будет готов, файл скачается сам.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <div className="flex items-center gap-2">
            <Checkbox
              id="readme"
              checked={includeReadme}
              onCheckedChange={(checked) => setIncludeReadme(checked === true)}
            />
            <Label htmlFor="readme">Включить файл «О пакете» (docx)</Label>
          </div>
          <Button
            type="button"
            disabled={building || buildZip.isPending}
            onClick={() => buildZip.mutate(sheets)}
          >
            {building ? 'Сборка…' : 'Собрать и скачать ZIP'}
          </Button>
          <GeneratedFileNote>
            В архиве — краткие файлы разделов. Это не полный комплект по макету приложения Б.
          </GeneratedFileNote>
        </CardContent>
      </Card>
    </ModuleScreenState>
  )
}