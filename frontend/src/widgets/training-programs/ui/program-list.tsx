import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { useTrainingPrograms } from '@/features/training-programs'
import { getModuleByCode } from '@/shared/config/modules'
import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Label } from '@/shared/ui/label'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { QueryState } from '@/shared/ui/query-state'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { MotionTableRow } from '@/shared/ui/visual-states'

type CabinetContext = { orgId: string; subscription?: SubscriptionMe }

export function ProgramListPage() {
  const { orgId } = useOutletContext<CabinetContext>()
  const moduleMeta = getModuleByCode('M06')
  const [progTitle, setProgTitle] = useState('')
  const [progType, setProgType] = useState('b')
  const [progHours, setProgHours] = useState('16')
  const [progPractice, setProgPractice] = useState('25')
  const [intTitle, setIntTitle] = useState('')
  const [intEmployeeId, setIntEmployeeId] = useState('')
  const [intProgramId, setIntProgramId] = useState('')
  const [readinessOrderId, setReadinessOrderId] = useState<string | null>(null)
  const [fromDate, setFromDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [toDate, setToDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [readinessText, setReadinessText] = useState<string | null>(null)

  const {
    curriculaQuery,
    internshipsQuery,
    employeesQuery,
    createProgMutation,
    approveMutation,
    patchProgMutation,
    createIntMutation,
    programWordMutation,
    programExcelMutation,
    internshipWordMutation,
    internshipExcelMutation,
    checkReadiness,
  } = useTrainingPrograms({
    orgId,
    progTitle,
    progType,
    progHours,
    progPractice,
    setProgTitle,
    intTitle,
    intEmployeeId,
    intProgramId,
    setIntTitle,
    fromDate,
    toDate,
    setReadinessOrderId,
    setReadinessText,
  })

  const empName = new Map(
    (employeesQuery.data ?? []).map((e) => [e.id, e.full_name] as const),
  )

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={curriculaQuery.error}
      isLoading={curriculaQuery.isLoading}
      title={moduleMeta?.title ?? 'Программы и стажировки'}
    >
    <div className="flex flex-col gap-6">
      <ModulePageHeader
        title={`${moduleMeta?.code ?? 'M06'} — ${moduleMeta?.title ?? 'Программы и стажировки'}`}
        description="Учебные программы, утверждение и приказы о стажировке."
      />
      <Tabs defaultValue="programs">
        <TabsList>
          <TabsTrigger value="programs">Программы</TabsTrigger>
          <TabsTrigger value="internships">Стажировки</TabsTrigger>
        </TabsList>
        <TabsContent value="programs" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Новая программа</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <FieldRow label="Название" id="prog-title" value={progTitle} onChange={setProgTitle} />
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="flex flex-col gap-1">
                  <Label htmlFor="prog-type">Вид программы</Label>
                  <select
                    id="prog-type"
                    className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                    value={progType}
                    onChange={(event) => {
                      const next = event.target.value
                      setProgType(next)
                      if (next === 'first_aid') {
                        setProgHours('8')
                        setProgPractice('50')
                      }
                      if (next === 'b') {
                        setProgHours('16')
                        setProgPractice('25')
                      }
                    }}
                  >
                    <option value="b">Программа Б</option>
                    <option value="first_aid">Первая помощь</option>
                  </select>
                </div>
                <FieldRow label="Часы" id="prog-hours" value={progHours} onChange={setProgHours} />
                <FieldRow
                  label="Доля практики, %"
                  id="prog-practice"
                  value={progPractice}
                  onChange={setProgPractice}
                />
              </div>
              <Button
                type="button"
                disabled={!progTitle.trim() || createProgMutation.isPending}
                onClick={() => createProgMutation.mutate()}
              >
                Создать
              </Button>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Реестр программ</CardTitle>
              <CardDescription>Статусы, часы и доля практики</CardDescription>
            </CardHeader>
            <CardContent>
              <QueryState
                isLoading={curriculaQuery.isLoading}
                error={curriculaQuery.error}
                isEmpty={(curriculaQuery.data?.length ?? 0) === 0}
                emptyTitle="Программ пока нет"
                emptyDescription="Укажите название, вид, часы и долю практики, затем создайте программу."
              >
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Программа</TableHead>
                      <TableHead>Статус</TableHead>
                      <TableHead>Часы / практика</TableHead>
                      <TableHead className="text-right">Действия</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {curriculaQuery.data?.map((p, index) => (
                      <MotionTableRow key={p.id} index={index}>
                        <TableCell>{p.title}</TableCell>
                        <TableCell>
                          <div className="flex flex-wrap gap-1">
                            <Badge variant="outline">{statusLabel(p.workflow_status)}</Badge>
                            {(Array.isArray(p.approval_blockers) ? p.approval_blockers : []).length > 0 ? (
                              <Badge variant="secondary">Есть замечания</Badge>
                            ) : null}
                          </div>
                        </TableCell>
                        <TableCell>
                          {p.total_hours} ч / {p.practice_percent}%
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex flex-wrap justify-end gap-2">
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() =>
                                patchProgMutation.mutate({
                                  id: p.id,
                                  total_hours: p.total_hours,
                                  practice_percent: Math.min(100, p.practice_percent + 5),
                                })
                              }
                            >
                              +5% практики
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              disabled={
                                p.workflow_status === 'approved' || approveMutation.isPending
                              }
                              onClick={() => approveMutation.mutate(p.id)}
                            >
                              Утвердить
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={programWordMutation.isPending}
                              onClick={() => programWordMutation.mutate(p.id)}
                            >
                              Скачать документ
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={programExcelMutation.isPending}
                              onClick={() => programExcelMutation.mutate(p.id)}
                            >
                              Скачать таблицу
                            </Button>
                          </div>
                        </TableCell>
                      </MotionTableRow>
                    ))}
                  </TableBody>
                </Table>
                <GeneratedFileNote />
              </QueryState>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="internships" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Новая стажировка</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <FieldRow
                label="Название приказа"
                id="int-title"
                value={intTitle}
                onChange={setIntTitle}
              />
              <div className="flex flex-col gap-1">
                <Label htmlFor="int-employee">Работник</Label>
                <select
                  id="int-employee"
                  className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                  value={intEmployeeId}
                  onChange={(e) => setIntEmployeeId(e.target.value)}
                >
                  <option value="">Выберите…</option>
                  {employeesQuery.data?.map((e) => (
                    <option key={e.id} value={e.id}>
                      {e.full_name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex flex-col gap-1">
                <Label htmlFor="int-program">Программа (необязательно)</Label>
                <select
                  id="int-program"
                  className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                  value={intProgramId}
                  onChange={(e) => setIntProgramId(e.target.value)}
                >
                  <option value="">Без привязки</option>
                  {curriculaQuery.data?.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title}
                    </option>
                  ))}
                </select>
              </div>
              <Button
                type="button"
                disabled={
                  !intTitle.trim() || !intEmployeeId || createIntMutation.isPending
                }
                onClick={() => createIntMutation.mutate()}
              >
                Создать приказ
              </Button>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Проверка смен (табель)</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3 sm:flex-row">
              <div className="flex flex-col gap-1">
                <Label htmlFor="from-date">Дата начала</Label>
                <Input
                  id="from-date"
                  type="date"
                  value={fromDate}
                  onChange={(e) => setFromDate(e.target.value)}
                />
              </div>
              <div className="flex flex-col gap-1">
                <Label htmlFor="to-date">Дата окончания</Label>
                <Input
                  id="to-date"
                  type="date"
                  value={toDate}
                  onChange={(e) => setToDate(e.target.value)}
                />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Журнал стажировок</CardTitle>
              <CardDescription>Приказы и готовность по сменам</CardDescription>
            </CardHeader>
            <CardContent>
              <QueryState
                isLoading={internshipsQuery.isLoading}
                error={internshipsQuery.error}
                isEmpty={(internshipsQuery.data?.length ?? 0) === 0}
                emptyTitle="Стажировок нет"
                emptyDescription="Выберите работника и создайте приказ о стажировке."
              >
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Приказ</TableHead>
                      <TableHead>Работник</TableHead>
                      <TableHead>Смен</TableHead>
                      <TableHead className="text-right">Готовность</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {internshipsQuery.data?.map((order, index) => (
                      <MotionTableRow key={order.id} index={index}>
                        <TableCell>{order.title}</TableCell>
                        <TableCell>{empName.get(order.employee_id) ?? order.employee_id}</TableCell>
                        <TableCell>{order.required_shifts}</TableCell>
                        <TableCell className="text-right">
                          <div className="flex flex-wrap justify-end gap-2">
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() => void checkReadiness(order.id)}
                            >
                              Проверить
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={internshipWordMutation.isPending}
                              onClick={() => internshipWordMutation.mutate(order.id)}
                            >
                              Скачать документ
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              disabled={internshipExcelMutation.isPending}
                              onClick={() => internshipExcelMutation.mutate(order.id)}
                            >
                              Скачать таблицу
                            </Button>
                          </div>
                        </TableCell>
                      </MotionTableRow>
                    ))}
                  </TableBody>
                </Table>
                <GeneratedFileNote />
              </QueryState>
            </CardContent>
          </Card>
          {readinessOrderId && readinessText ? (
            <Card>
              <CardContent className="pt-6 text-sm">{readinessText}</CardContent>
            </Card>
          ) : null}
        </TabsContent>
      </Tabs>
    </div>
    </ModuleAccessGate>
  )
}

type FieldRowProps = {
  label: string
  id: string
  value: string
  onChange: (value: string) => void
}

function FieldRow({ label, id, value, onChange }: FieldRowProps) {
  return (
    <div className="flex flex-col gap-1">
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  )
}