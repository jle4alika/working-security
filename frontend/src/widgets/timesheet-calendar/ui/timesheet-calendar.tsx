import { useMemo, useState } from 'react'
import { Link, useOutletContext } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { useTimesheetCalendar } from '@/features/timesheet-calendar'
import { cabinetModulePath } from '@/shared/config/module-routes'
import { getModuleByCode } from '@/shared/config/modules'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { QueryState } from '@/shared/ui/query-state'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { MotionTableRow } from '@/shared/ui/visual-states'

type CabinetContext = { orgId: string; subscription?: SubscriptionMe }

function daysInMonth(year: number, month: number): number {
  return new Date(year, month, 0).getDate()
}

export function TimesheetCalendarPage() {
  const { orgId } = useOutletContext<CabinetContext>()
  const moduleMeta = getModuleByCode('M07')
  const now = new Date()
  const [year, setYear] = useState(now.getFullYear())
  const [month, setMonth] = useState(now.getMonth() + 1)
  const { employeesQuery, gridQuery, saveCellMutation, exportMutation } = useTimesheetCalendar(
    orgId,
    year,
    month,
  )

  const cellMap = useMemo(() => {
    const map = new Map<string, string>()
    for (const cell of gridQuery.data?.cells ?? []) {
      map.set(`${cell.employee_id}:${cell.cell_date}`, cell.time_code)
    }
    return map
  }, [gridQuery.data?.cells])

  const dayCount = daysInMonth(year, month)
  const days = Array.from({ length: dayCount }, (_, i) => i + 1)
  const isLoading = employeesQuery.isLoading || gridQuery.isLoading
  const error = employeesQuery.error ?? gridQuery.error

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={error}
      isLoading={isLoading}
      title={moduleMeta?.title ?? 'Табель Т-13'}
    >
    <div className="flex flex-col gap-6">
      <ModulePageHeader
        title={`${moduleMeta?.code ?? 'M07'} — ${moduleMeta?.title ?? 'Табель Т-13'}`}
        description="Сетка явок по месяцу и выгрузка формы Т-13."
        actions={
          <Button
            type="button"
            variant="outline"
            disabled={exportMutation.isPending}
            onClick={() => exportMutation.mutate()}
          >
            Экспорт Т-13
          </Button>
        }
      />
      <GeneratedFileNote>
        Файл Т-13 — шаблон с сервера, не заполненный бланк приложения Б.
      </GeneratedFileNote>
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Период</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row">
          <div className="flex flex-col gap-1">
            <Label htmlFor="ts-year">Год</Label>
            <Input
              id="ts-year"
              type="number"
              min={2000}
              max={2100}
              value={year}
              onChange={(e) => setYear(Number(e.target.value))}
            />
          </div>
          <div className="flex flex-col gap-1">
            <Label htmlFor="ts-month">Месяц</Label>
            <Input
              id="ts-month"
              type="number"
              min={1}
              max={12}
              value={month}
              onChange={(e) => setMonth(Number(e.target.value))}
            />
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Табель месяца</CardTitle>
          <CardDescription>
            {employeesQuery.data?.length ?? 0} работников, {dayCount} дней
          </CardDescription>
        </CardHeader>
        <CardContent>
          <QueryState
            isLoading={isLoading}
            error={error}
            isEmpty={(employeesQuery.data?.length ?? 0) === 0}
            emptyTitle="Нет работников для табеля"
            emptyDescription="Сначала заведите работников в реестре (модуль M05)."
            emptyAction={
              <Button type="button" variant="secondary" asChild>
                <Link to={cabinetModulePath(orgId, 'M05')}>Открыть реестр работников</Link>
              </Button>
            }
          >
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="sticky left-0 bg-background">Работник</TableHead>
                    {days.map((d) => (
                      <TableHead key={d} className="min-w-11 text-center text-sm">
                        {d}
                      </TableHead>
                    ))}
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {employeesQuery.data?.map((emp, index) => (
                    <MotionTableRow key={emp.id} index={index}>
                      <TableCell className="sticky left-0 bg-background text-sm">
                        {emp.full_name}
                      </TableCell>
                      {days.map((d) => {
                        const cellDate = `${year}-${String(month).padStart(2, '0')}-${String(d).padStart(2, '0')}`
                        const code = cellMap.get(`${emp.id}:${cellDate}`) ?? ''
                        return (
                          <TableCell key={d} className="px-1.5 py-1.5">
                            <Input
                              key={`${cellDate}:${code}`}
                              className="h-10 w-11 px-1 text-center text-sm"
                              maxLength={4}
                              defaultValue={code}
                              onBlur={(e) => {
                                const next = e.target.value.trim()
                                if (next === code) return
                                saveCellMutation.mutate({
                                  employeeId: emp.id,
                                  day: d,
                                  timeCode: next || 'Я',
                                })
                              }}
                            />
                          </TableCell>
                        )
                      })}
                    </MotionTableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </QueryState>
        </CardContent>
      </Card>
    </div>
    </ModuleAccessGate>
  )
}