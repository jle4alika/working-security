import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'
import type { VaccinationEvent } from '@/entities/vaccination'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { useVaccinationCalendar } from '@/features/vaccination-calendar'
import { getModuleByCode } from '@/shared/config/modules'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { OptionsSelect } from '@/shared/ui/options-select'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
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

import { EmployeeMultiPicker } from '@/widgets/vaccination-calendar/ui/employee-multi-picker'

type CabinetContext = { orgId: string; subscription?: SubscriptionMe }

const RECORD_STATUS_OPTIONS = [
  ['done', 'Выполнено'],
  ['due', 'Срок'],
  ['overdue', 'Просрочка'],
  ['refusal', 'Отказ'],
  ['exemption', 'Медотвод'],
  ['immunity', 'Иммунитет'],
] as const

const STATUS_LABELS: Record<string, string> = {
  done: 'Выполнено',
  due: 'Срок',
  overdue: 'Просрочка',
  refusal: 'Отказ',
  refused: 'Отказ',
  exemption: 'Медотвод',
  immunity: 'Иммунитет',
  immune: 'Иммунитет',
}

export function VaccinationDashboardPage() {
  const { orgId } = useOutletContext<CabinetContext>()
  const moduleMeta = getModuleByCode('M09')
  const [year, setYear] = useState(new Date().getFullYear())
  const [bulkOpen, setBulkOpen] = useState(false)
  const [visitTitle, setVisitTitle] = useState('Массовая вакцинация')
  const [bulkEmployeeIds, setBulkEmployeeIds] = useState<string[]>([])
  const [bulkVaccine, setBulkVaccine] = useState('')
  const [bulkDate, setBulkDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [cardEmployeeId, setCardEmployeeId] = useState('')
  const [singleTitle, setSingleTitle] = useState('')
  const [singleEmployeeId, setSingleEmployeeId] = useState('')
  const [singleVaccine, setSingleVaccine] = useState('')
  const [singleDate, setSingleDate] = useState(() => new Date().toISOString().slice(0, 10))
  const {
    calendarQuery,
    eventsQuery,
    overdueQuery,
    employeesQuery,
    cardQuery,
    bulkMutation,
    createMutation,
    patchStatus,
    submitSingle,
    submitBulk,
    wordMutation,
    excelMutation,
  } = useVaccinationCalendar({
      orgId,
      year,
      visitTitle,
      bulkEmployeeIds,
      bulkVaccine,
      bulkDate,
      setBulkOpen,
      onBulkCreated: () => setBulkEmployeeIds([]),
      cardEmployeeId,
      singleTitle,
      singleEmployeeId,
      singleVaccine,
      singleDate,
      onSingleCreated: () => {
        setSingleTitle('')
        setSingleEmployeeId('')
        setSingleVaccine('')
      },
    })

  const statusControl = (event: VaccinationEvent) => (
    <Select
      value={event.record_status}
      disabled={patchStatus.isPending}
      onValueChange={(recordStatus) =>
        patchStatus.mutate({ eventId: event.id, recordStatus })
      }
    >
      <SelectTrigger
        className="h-9 w-full max-w-48"
        aria-label={`Статус: ${event.title}`}
      >
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {RECORD_STATUS_OPTIONS.map(([value, label]) => (
          <SelectItem key={value} value={value}>
            {label}
          </SelectItem>
        ))}
        {RECORD_STATUS_OPTIONS.some(([value]) => value === event.record_status) ? null : (
          <SelectItem value={event.record_status}>
            {statusLabel(event.record_status)}
          </SelectItem>
        )}
      </SelectContent>
    </Select>
  )

  const monthNames = [
    'Янв',
    'Фев',
    'Мар',
    'Апр',
    'Май',
    'Июн',
    'Июл',
    'Авг',
    'Сен',
    'Окт',
    'Ноя',
    'Дек',
  ]

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={calendarQuery.error}
      isLoading={calendarQuery.isLoading}
      title={moduleMeta?.title ?? 'Прививки'}
    >
    <div className="flex flex-col gap-6">
      <ModulePageHeader
        title={`${moduleMeta?.code ?? 'M09'} — ${moduleMeta?.title ?? 'Прививки'}`}
        description="Календарь на год, просрочки и массовая запись после визита."
        actions={
          <Button type="button" onClick={() => setBulkOpen(true)}>
            Массовая запись после визита
          </Button>
        }
      />
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Одна запись прививки</CardTitle>
          <CardDescription>
            Для одного работника без визита массовой вакцинации. Заполните поля и нажмите «Сохранить запись».
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <div className="flex flex-col gap-1 sm:col-span-2 lg:col-span-3">
            <Label htmlFor="vac-single-title">Название события (необязательно)</Label>
            <Input
              id="vac-single-title"
              value={singleTitle}
              onChange={(e) => setSingleTitle(e.target.value)}
              placeholder="Например: ревакцинация гепатит B"
            />
          </div>
          <div className="flex flex-col gap-1">
            <Label htmlFor="vac-single-employee">Работник</Label>
            <OptionsSelect
              id="vac-single-employee"
              value={singleEmployeeId}
              onValueChange={setSingleEmployeeId}
              allowEmpty
              placeholder="Выберите…"
              options={(employeesQuery.data ?? []).map((employee) => ({
                value: employee.id,
                label: employee.full_name,
              }))}
            />
          </div>
          <div className="flex flex-col gap-1">
            <Label htmlFor="vac-single-vaccine">Вакцина</Label>
            <Input
              id="vac-single-vaccine"
              value={singleVaccine}
              onChange={(e) => setSingleVaccine(e.target.value)}
              placeholder="Код или название"
            />
          </div>
          <div className="flex flex-col gap-1">
            <Label htmlFor="vac-single-date">Дата</Label>
            <Input
              id="vac-single-date"
              type="date"
              value={singleDate}
              onChange={(e) => setSingleDate(e.target.value)}
            />
          </div>
          <div className="flex items-end sm:col-span-2 lg:col-span-3">
            <Button type="button" disabled={createMutation.isPending} onClick={submitSingle}>
              Сохранить запись
            </Button>
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Период календаря</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-1 sm:max-w-xs">
          <Label htmlFor="vac-year">Год календаря</Label>
          <Input
            id="vac-year"
            type="number"
            min={2000}
            max={2100}
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
          />
        </CardContent>
      </Card>
      <Tabs defaultValue="calendar">
        <TabsList>
          <TabsTrigger value="calendar">Календарь</TabsTrigger>
          <TabsTrigger value="overdue">
            Просрочки
            {overdueQuery.data?.count ? ` (${overdueQuery.data.count})` : ''}
          </TabsTrigger>
        </TabsList>
        <TabsContent value="calendar" className="flex flex-col gap-4">
          <QueryState
            isLoading={calendarQuery.isLoading}
            error={calendarQuery.error}
            isEmpty={(calendarQuery.data?.months?.length ?? 0) === 0}
            emptyTitle="Календарь пуст"
            emptyDescription="Нажмите «Массовая запись после визита» в шапке или заполните блок «Одна запись прививки» ниже. Если работников нет — сначала добавьте их в M05."
          >
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {(calendarQuery.data?.months ?? []).map((m) => (
                <Card key={m.month}>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">
                      {monthNames[m.month - 1] ?? m.month}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="flex flex-col gap-2 text-sm">
                    <span>Событий: {(m.events ?? []).length}</span>
                    <div className="flex flex-wrap gap-1">
                      {Object.entries(
                        (m.events ?? []).reduce<Record<string, number>>((acc, ev) => {
                          const key = ev.effective_record_status
                          acc[key] = (acc[key] ?? 0) + 1
                          return acc
                        }, {}),
                      ).map(([status, count]) => (
                        <Badge key={status} variant="secondary">
                          {STATUS_LABELS[status] ?? statusLabel(status)}: {count}
                        </Badge>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </QueryState>
        </TabsContent>
        <TabsContent value="overdue">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Просроченные события</CardTitle>
              <CardDescription>{overdueQuery.data?.count ?? 0} записей требуют внимания</CardDescription>
            </CardHeader>
            <CardContent>
              <QueryState
                isLoading={overdueQuery.isLoading}
                error={overdueQuery.error}
                isEmpty={(overdueQuery.data?.count ?? 0) === 0}
                emptyTitle="Просрочек нет"
                emptyDescription="Все плановые прививки в этом году в сроке."
              >
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Событие</TableHead>
                      <TableHead>Вакцина</TableHead>
                      <TableHead>Статус</TableHead>
                      <TableHead>Отметка</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(overdueQuery.data?.items ?? []).map((ev, index) => (
                      <MotionTableRow key={ev.id} index={index}>
                        <TableCell>{ev.title}</TableCell>
                        <TableCell>{ev.vaccine_code}</TableCell>
                        <TableCell>
                          <Badge variant="destructive">
                            {STATUS_LABELS[ev.effective_record_status] ?? statusLabel(ev.effective_record_status)}
                          </Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex flex-col items-start gap-2">
                            {statusControl(ev)}
                            {ev.employee_id ? (
                              <Button
                                type="button"
                                size="sm"
                                variant="ghost"
                                onClick={() => setCardEmployeeId(ev.employee_id ?? '')}
                              >
                                Карточка работника
                              </Button>
                            ) : null}
                            <div className="flex flex-wrap gap-1">
                              <Button
                                type="button"
                                size="sm"
                                variant="outline"
                                disabled={wordMutation.isPending}
                                onClick={() => wordMutation.mutate(ev.id)}
                              >
                                Скачать документ
                              </Button>
                              <Button
                                type="button"
                                size="sm"
                                variant="outline"
                                disabled={excelMutation.isPending}
                                onClick={() => excelMutation.mutate(ev.id)}
                              >
                                Скачать таблицу
                              </Button>
                            </div>
                          </div>
                        </TableCell>
                      </MotionTableRow>
                    ))}
                  </TableBody>
                </Table>
              </QueryState>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Записи прививок</CardTitle>
          <CardDescription>Краткая выгрузка Word или Excel по каждой записи.</CardDescription>
        </CardHeader>
        <CardContent>
          <QueryState
            isLoading={eventsQuery.isLoading}
            error={eventsQuery.error}
            isEmpty={(eventsQuery.data?.length ?? 0) === 0}
            emptyTitle="Записей нет"
            emptyDescription="Сохраните одну запись в блоке выше или откройте «Массовая запись после визита» в шапке страницы."
          >
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Событие</TableHead>
                  <TableHead>Вакцина</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead className="text-right">Выгрузка</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(eventsQuery.data ?? []).map((event, index) => (
                  <MotionTableRow key={event.id} index={index}>
                    <TableCell>{event.title}</TableCell>
                    <TableCell>{event.vaccine_code}</TableCell>
                    <TableCell>
                      {STATUS_LABELS[event.effective_record_status] ??
                        statusLabel(event.effective_record_status)}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex flex-wrap justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={wordMutation.isPending}
                          onClick={() => wordMutation.mutate(event.id)}
                        >
                          Скачать документ
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={excelMutation.isPending}
                          onClick={() => excelMutation.mutate(event.id)}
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
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Карточка прививок работника</CardTitle>
          <CardDescription>События и просрочки по выбранному человеку из реестра.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          <Label htmlFor="vac-card-employee">Работник</Label>
          <OptionsSelect
            id="vac-card-employee"
            className="max-w-md"
            value={cardEmployeeId}
            onValueChange={setCardEmployeeId}
            allowEmpty
            placeholder="Выберите…"
            options={(employeesQuery.data ?? []).map((employee) => ({
              value: employee.id,
              label: employee.full_name,
            }))}
          />
          {cardEmployeeId ? (
            <QueryState
              isLoading={cardQuery.isLoading}
              error={cardQuery.error}
              isEmpty={!cardQuery.data}
              emptyTitle="Карточка не загрузилась"
              emptyDescription="Выберите работника ещё раз."
            >
              {cardQuery.data ? (
                <div className="flex flex-col gap-3 text-sm">
                  <p>
                    {cardQuery.data.full_name}. Просрочек: {cardQuery.data.overdue_count}
                  </p>
                  {(cardQuery.data.events ?? []).length === 0 ? (
                    <p className="text-muted-foreground">Записей прививок нет.</p>
                  ) : (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Событие</TableHead>
                          <TableHead>Вакцина</TableHead>
                          <TableHead>Отметка</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {cardQuery.data.events.map((event) => (
                          <TableRow key={event.id}>
                            <TableCell>{event.title}</TableCell>
                            <TableCell>{event.vaccine_code}</TableCell>
                            <TableCell>
                              <div className="flex flex-col items-start gap-2">
                                {statusControl(event)}
                                <div className="flex flex-wrap gap-1">
                                  <Button
                                    type="button"
                                    size="sm"
                                    variant="outline"
                                    disabled={wordMutation.isPending}
                                    onClick={() => wordMutation.mutate(event.id)}
                                  >
                                    Скачать документ
                                  </Button>
                                  <Button
                                    type="button"
                                    size="sm"
                                    variant="outline"
                                    disabled={excelMutation.isPending}
                                    onClick={() => excelMutation.mutate(event.id)}
                                  >
                                    Скачать таблицу
                                  </Button>
                                </div>
                              </div>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  )}
                </div>
              ) : null}
            </QueryState>
          ) : null}
        </CardContent>
      </Card>
      <Dialog open={bulkOpen} onOpenChange={setBulkOpen}>
        <DialogContent className="max-h-[min(90vh,640px)] overflow-y-auto sm:max-w-lg">
          <DialogHeader>
            <DialogTitle>Массовая запись после визита</DialogTitle>
            <DialogDescription>
              Укажите название визита, отметьте всех привитых работников, вакцину и дату — записи создадутся
              одним сохранением.
            </DialogDescription>
          </DialogHeader>
          <div className="flex flex-col gap-3">
            <div className="flex flex-col gap-1">
              <Label htmlFor="visit-title">Визит</Label>
              <Input
                id="visit-title"
                value={visitTitle}
                onChange={(e) => setVisitTitle(e.target.value)}
              />
            </div>
            <EmployeeMultiPicker
              id="bulk-employees"
              employees={employeesQuery.data ?? []}
              selectedIds={bulkEmployeeIds}
              onChange={setBulkEmployeeIds}
              disabled={bulkMutation.isPending || employeesQuery.isLoading}
            />
            <div className="flex flex-col gap-1">
              <Label htmlFor="bulk-vaccine">Вакцина</Label>
              <Input
                id="bulk-vaccine"
                value={bulkVaccine}
                onChange={(e) => setBulkVaccine(e.target.value)}
                placeholder="Например: грипп, гепатит B"
              />
            </div>
            <div className="flex flex-col gap-1">
              <Label htmlFor="bulk-date">Дата</Label>
              <Input
                id="bulk-date"
                type="date"
                value={bulkDate}
                onChange={(e) => setBulkDate(e.target.value)}
              />
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setBulkOpen(false)}>
              Отмена
            </Button>
            <Button
              type="button"
              disabled={bulkMutation.isPending || bulkEmployeeIds.length === 0}
              onClick={submitBulk}
            >
              {bulkEmployeeIds.length > 0
                ? `Записать (${bulkEmployeeIds.length})`
                : 'Записать'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
    </ModuleAccessGate>
  )
}