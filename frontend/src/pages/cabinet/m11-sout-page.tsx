import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

import { useSout } from '@/features/sout'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/shared/ui/field'
import { FileUploadField } from '@/shared/ui/file-upload-field'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
const DEFAULT_MAPPING = {
  workplace_number: 'workplace_number',
  title: 'title',
  factor_group: 'factor_group',
  assessment_class: 'assessment_class',
}

const MAPPING_FIELDS = [
  { key: 'workplace_number', label: 'Номер рабочего места', id: 'map-workplace' },
  { key: 'title', label: 'Название рабочего места', id: 'map-title' },
  { key: 'factor_group', label: 'Группа факторов', id: 'map-factor' },
  { key: 'assessment_class', label: 'Класс условий труда', id: 'map-class' },
] as const

function mappingFromJob(raw: unknown): typeof DEFAULT_MAPPING {
  const source = raw && typeof raw === 'object' ? (raw as Record<string, unknown>) : {}
  const pick = (key: keyof typeof DEFAULT_MAPPING) =>
    typeof source[key] === 'string' && source[key].trim() ? source[key] : DEFAULT_MAPPING[key]
  return {
    workplace_number: pick('workplace_number'),
    title: pick('title'),
    factor_group: pick('factor_group'),
    assessment_class: pick('assessment_class'),
  }
}

export function M11SoutPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const orgId = orgIdParam ?? ''
  const [importTitle, setImportTitle] = useState('Импорт СОУТ')
  const [useStub, setUseStub] = useState(true)
  const [importFile, setImportFile] = useState<File | null>(null)
  const [activeJobId, setActiveJobId] = useState<string | null>(null)
  const [columnMapping, setColumnMapping] = useState(DEFAULT_MAPPING)
  const [manualTitle, setManualTitle] = useState('')
  const [manualNumber, setManualNumber] = useState('')
  const [manualFactorGroup, setManualFactorGroup] = useState('')
  const [manualAssessmentClass, setManualAssessmentClass] = useState('')
  const [selectedWorkplaceId, setSelectedWorkplaceId] = useState<string | null>(null)
  const [editTitle, setEditTitle] = useState('')
  const [editNumber, setEditNumber] = useState('')
  const [editFactorGroup, setEditFactorGroup] = useState('')
  const [editAssessmentClass, setEditAssessmentClass] = useState('')

  const {
    workplacesQuery,
    jobQuery,
    startImportMutation,
    saveMappingMutation,
    commitMutation,
    createWorkplaceMutation,
    patchWorkplaceMutation,
    fgisMutation,
    wordMutation,
    excelMutation,
  } = useSout({
      orgId,
      importTitle,
      useStub,
      importFile,
      activeJobId,
      columnMapping,
      onImportCreated: (job) => {
        setActiveJobId(job.id)
        setColumnMapping(mappingFromJob(job.column_mapping))
      },
      manualTitle,
      manualNumber,
      manualFactorGroup,
      manualAssessmentClass,
      selectedWorkplaceId,
      editTitle,
      editNumber,
      editFactorGroup,
      editAssessmentClass,
      onWorkplaceCreated: () => {
        setManualTitle('')
        setManualNumber('')
        setManualFactorGroup('')
        setManualAssessmentClass('')
      },
    })

  const selectedWorkplace = (workplacesQuery.data ?? []).find((row) => row.id === selectedWorkplaceId)

  useEffect(() => {
    if (!selectedWorkplace) return
    setEditTitle(selectedWorkplace.title)
    setEditNumber(selectedWorkplace.workplace_number ?? '')
    setEditFactorGroup(
      selectedWorkplace.factor_group != null ? String(selectedWorkplace.factor_group) : '',
    )
    setEditAssessmentClass(
      selectedWorkplace.assessment_class != null ? String(selectedWorkplace.assessment_class) : '',
    )
  }, [selectedWorkplace])

  return (
    <ModuleAccessGate orgId={orgId} error={workplacesQuery.error} isLoading={workplacesQuery.isLoading} title="СОУТ">
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold tracking-tight">M11 — СОУТ</h1>
          <p className="text-sm text-muted-foreground">
            Рабочие места, загрузка таблицы и файл для ФГИС СОУТ.
          </p>
        </div>

        <Tabs defaultValue="places">
          <TabsList>
            <TabsTrigger value="places">Рабочие места</TabsTrigger>
            <TabsTrigger value="import">Импорт</TabsTrigger>
            <TabsTrigger value="fgis">Файл ФГИС</TabsTrigger>
          </TabsList>

          <TabsContent value="places" className="flex flex-col gap-4">
            <Card>
              <CardHeader>
                <CardTitle>Добавить рабочее место вручную</CardTitle>
                <CardDescription>
                  Одна карточка без импорта таблицы. Укажите номер, название и при необходимости группу факторов (1–14) и класс (1–4).
                </CardDescription>
              </CardHeader>
              <CardContent>
                <FieldGroup>
                  <Field>
                    <FieldLabel htmlFor="sout-manual-title">Название</FieldLabel>
                    <Input
                      id="sout-manual-title"
                      value={manualTitle}
                      onChange={(event) => setManualTitle(event.target.value)}
                    />
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="sout-manual-number">Номер рабочего места</FieldLabel>
                    <Input
                      id="sout-manual-number"
                      value={manualNumber}
                      onChange={(event) => setManualNumber(event.target.value)}
                      placeholder="Необязательно — сгенерируется автоматически"
                    />
                  </Field>
                  <div className="grid gap-3 sm:grid-cols-2">
                    <Field>
                      <FieldLabel htmlFor="sout-manual-factor">Группа факторов</FieldLabel>
                      <Input
                        id="sout-manual-factor"
                        type="number"
                        min={1}
                        max={14}
                        value={manualFactorGroup}
                        onChange={(event) => setManualFactorGroup(event.target.value)}
                      />
                    </Field>
                    <Field>
                      <FieldLabel htmlFor="sout-manual-class">Класс условий труда</FieldLabel>
                      <Input
                        id="sout-manual-class"
                        type="number"
                        min={1}
                        max={4}
                        value={manualAssessmentClass}
                        onChange={(event) => setManualAssessmentClass(event.target.value)}
                      />
                    </Field>
                  </div>
                  <Button
                    type="button"
                    disabled={!manualTitle.trim() || createWorkplaceMutation.isPending}
                    onClick={() => createWorkplaceMutation.mutate()}
                  >
                    Добавить рабочее место
                  </Button>
                </FieldGroup>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>Список рабочих мест</CardTitle>
                <CardDescription>{(workplacesQuery.data ?? []).length} записей</CardDescription>
              </CardHeader>
              <CardContent>
                {(workplacesQuery.data ?? []).length === 0 ? (
                  <EmptyStateCard
                    title="Рабочих мест пока нет"
                    description="Нажмите «Добавить рабочее место» в форме выше или перейдите на вкладку «Импорт», создайте задачу и нажмите «Зафиксировать импорт»."
                  />
                ) : (
                <div className="flex flex-col gap-3">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>№</TableHead>
                      <TableHead>Название</TableHead>
                      <TableHead>Группа факторов</TableHead>
                      <TableHead>Класс</TableHead>
                      <TableHead className="text-right">Выгрузка</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(workplacesQuery.data ?? []).map((row) => (
                      <TableRow
                        key={row.id}
                        className="cursor-pointer"
                        data-state={selectedWorkplaceId === row.id ? 'selected' : undefined}
                        onClick={() => setSelectedWorkplaceId(row.id)}
                      >
                        <TableCell>{row.workplace_number || '—'}</TableCell>
                        <TableCell>{row.title}</TableCell>
                        <TableCell>{row.factor_group ?? '—'}</TableCell>
                        <TableCell>{row.assessment_class ?? '—'}</TableCell>
                        <TableCell className="text-right">
                          <div className="flex flex-wrap justify-end gap-2">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={wordMutation.isPending}
                              onClick={() => wordMutation.mutate(row.id)}
                            >
                              Скачать документ
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={excelMutation.isPending}
                              onClick={() => excelMutation.mutate(row.id)}
                            >
                              Скачать таблицу
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                <GeneratedFileNote />
                </div>
                )}
              </CardContent>
            </Card>
            {selectedWorkplace ? (
              <Card>
                <CardHeader>
                  <CardTitle>Редактирование карточки</CardTitle>
                  <CardDescription>
                    Строка «{selectedWorkplace.title}». Измените поля и нажмите «Сохранить изменения».
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <FieldGroup>
                    <Field>
                      <FieldLabel htmlFor="sout-edit-title">Название</FieldLabel>
                      <Input
                        id="sout-edit-title"
                        value={editTitle}
                        onChange={(event) => setEditTitle(event.target.value)}
                      />
                    </Field>
                    <Field>
                      <FieldLabel htmlFor="sout-edit-number">Номер</FieldLabel>
                      <Input
                        id="sout-edit-number"
                        value={editNumber}
                        onChange={(event) => setEditNumber(event.target.value)}
                      />
                    </Field>
                    <div className="grid gap-3 sm:grid-cols-2">
                      <Field>
                        <FieldLabel htmlFor="sout-edit-factor">Группа факторов</FieldLabel>
                        <Input
                          id="sout-edit-factor"
                          type="number"
                          min={1}
                          max={14}
                          value={editFactorGroup}
                          onChange={(event) => setEditFactorGroup(event.target.value)}
                        />
                      </Field>
                      <Field>
                        <FieldLabel htmlFor="sout-edit-class">Класс</FieldLabel>
                        <Input
                          id="sout-edit-class"
                          type="number"
                          min={1}
                          max={4}
                          value={editAssessmentClass}
                          onChange={(event) => setEditAssessmentClass(event.target.value)}
                        />
                      </Field>
                    </div>
                    <Button
                      type="button"
                      disabled={patchWorkplaceMutation.isPending}
                      onClick={() => patchWorkplaceMutation.mutate()}
                    >
                      Сохранить изменения
                    </Button>
                  </FieldGroup>
                </CardContent>
              </Card>
            ) : null}
          </TabsContent>

          <TabsContent value="import" className="flex flex-col gap-4">
            <Alert>
              <AlertTitle>Формат .xls</AlertTitle>
              <AlertDescription>
                Загрузите таблицу в формате CSV. Файл Excel (.xls, .xlsx) сначала сохраните через «Сохранить как» → CSV.
              </AlertDescription>
            </Alert>
            <Card>
              <CardHeader>
                <CardTitle>Новый импорт</CardTitle>
              </CardHeader>
              <CardContent>
                <FieldGroup>
                  <Field>
                    <FieldLabel htmlFor="import-title">Название задачи</FieldLabel>
                    <Input id="import-title" value={importTitle} onChange={(e) => setImportTitle(e.target.value)} />
                  </Field>
                  <div className="flex items-center gap-2">
                    <Checkbox
                      id="use-stub"
                      checked={useStub}
                      onCheckedChange={(checked) => setUseStub(checked === true)}
                    />
                    <Label htmlFor="use-stub">Проверить на примере, без своего файла</Label>
                  </div>
                  {useStub ? null : (
                    <Field>
                      <FieldLabel htmlFor="import-file">Файл таблицы (CSV)</FieldLabel>
                      <FileUploadField
                        id="import-file"
                        hideLabel
                        accept=".csv,text/csv"
                        file={importFile}
                        chooseLabel="Выбрать CSV"
                        changeLabel="Заменить CSV"
                        onFileChange={setImportFile}
                      />
                    </Field>
                  )}
                  <Button
                    type="button"
                    disabled={!importTitle.trim() || startImportMutation.isPending}
                    onClick={() => startImportMutation.mutate()}
                  >
                    Создать импорт
                  </Button>
                </FieldGroup>
              </CardContent>
            </Card>

            {activeJobId && jobQuery.data ? (
              <Card>
                <CardHeader>
                  <CardTitle>Задача {activeJobId.slice(0, 8)}…</CardTitle>
                  <CardDescription>Состояние: {statusLabel(jobQuery.data.status)}</CardDescription>
                </CardHeader>
                <CardContent className="flex flex-col gap-4">
                  <FieldGroup>
                    <FieldDescription>
                      Укажите заголовок столбца в файле для каждого поля карточки. Для примера без своего
                      файла заголовки уже совпадают с образцом.
                    </FieldDescription>
                    {MAPPING_FIELDS.map((field) => (
                      <Field key={field.key}>
                        <FieldLabel htmlFor={field.id}>{field.label}</FieldLabel>
                        <Input
                          id={field.id}
                          value={columnMapping[field.key]}
                          onChange={(event) =>
                            setColumnMapping((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }
                        />
                      </Field>
                    ))}
                  </FieldGroup>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      disabled={saveMappingMutation.isPending}
                      onClick={() => saveMappingMutation.mutate()}
                    >
                      Сохранить сопоставление
                    </Button>
                    <Button type="button" disabled={commitMutation.isPending} onClick={() => commitMutation.mutate()}>
                      Зафиксировать импорт
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : null}
          </TabsContent>

          <TabsContent value="fgis" className="flex flex-col gap-4">
            <Card>
              <CardHeader>
                <CardTitle>Выгрузка XML ФГИС</CardTitle>
                <CardDescription>
                  Файл со списком рабочих мест для загрузки в ФГИС СОУТ.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button type="button" disabled={fgisMutation.isPending} onClick={() => fgisMutation.mutate()}>
                  Скачать XML ФГИС
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </ModuleAccessGate>
  )
}