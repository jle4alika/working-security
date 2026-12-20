import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'

import type { OrgImportType } from '@/entities/employee'
import type { SubscriptionMe } from '@/entities/subscription'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { useEmployeeRegistry } from '@/features/employee-registry'
import { getModuleByCode } from '@/shared/config/modules'
import { Alert, AlertDescription } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { importTypeLabel, statusLabel } from '@/shared/lib/ru-labels'
import { Label } from '@/shared/ui/label'
import { ModulePageHeader } from '@/shared/ui/module-page-header'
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

function importRegistryNote(payload: Record<string, unknown> | undefined): string {
  if (!payload) return ''
  const parts: string[] = []
  if (typeof payload.created_count === 'number') {
    parts.push(`В реестр добавлено: ${payload.created_count}.`)
  }
  const warnings = payload.duplicate_warnings
  if (Array.isArray(warnings) && warnings.length > 0) {
    parts.push('Повтор ФИО отмечен предупреждением.')
  }
  return parts.length ? ` ${parts.join(' ')}` : ''
}

export function EmployeeRegistryPage() {
  const { orgId } = useOutletContext<CabinetContext>()
  const moduleMeta = getModuleByCode('M05')
  const [includeArchived, setIncludeArchived] = useState(false)
  const [newEmpName, setNewEmpName] = useState('')
  const [newEmpPosition, setNewEmpPosition] = useState('')
  const [newEmpDepartmentId, setNewEmpDepartmentId] = useState('')
  const [newDeptName, setNewDeptName] = useState('')
  const [editDeptId, setEditDeptId] = useState<string | null>(null)
  const [editDeptName, setEditDeptName] = useState('')
  const [eligibilityEmpId, setEligibilityEmpId] = useState<string | null>(null)
  const [eligibilityDate, setEligibilityDate] = useState(
    () => new Date().toISOString().slice(0, 10),
  )
  const [eligibilityResult, setEligibilityResult] = useState<string | null>(null)
  const [eligibilityError, setEligibilityError] = useState<string | null>(null)
  const [importType, setImportType] = useState<OrgImportType>('zup_employees')
  const [importTitle, setImportTitle] = useState('')
  const [importFile, setImportFile] = useState<File | null>(null)
  const [importJobId, setImportJobId] = useState<string | null>(null)
  const [importActionError, setImportActionError] = useState<string | null>(null)

  const {
    employeesQuery,
    departmentsQuery,
    createEmpMutation,
    createDeptMutation,
    patchDeptMutation,
    assignDepartmentMutation,
    archiveMutation,
    importJobQuery,
    journalMutation,
    checkEligibility,
    runImport,
  } = useEmployeeRegistry({
    orgId,
    includeArchived,
    eligibilityDate,
    setEligibilityEmpId,
    setEligibilityResult,
    setEligibilityError,
    importType,
    importTitle,
    importFile,
    importJobId,
    setImportJobId,
    setImportActionError,
    newEmpName,
    newEmpPosition,
    newEmpDepartmentId,
    setNewEmpName,
    setNewEmpPosition,
    setNewEmpDepartmentId,
    newDeptName,
    setNewDeptName,
    setEditDeptId,
  })

  const deptNameById = new Map(
    (departmentsQuery.data ?? []).map((d) => [d.id, d.name] as const),
  )

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={employeesQuery.error}
      isLoading={employeesQuery.isLoading}
      title={moduleMeta?.title ?? 'Работники и обучение'}
    >
    <div className="flex flex-col gap-6">
      <ModulePageHeader
        title={`${moduleMeta?.code ?? 'M05'} — ${moduleMeta?.title ?? 'Работники и обучение'}`}
        description="Реестр работников, подразделения и проверка допуска к обучению. Распознанный импорт с ФИО записывает работников в реестр этой организации."
      />
      <Tabs defaultValue="employees">
        <TabsList>
          <TabsTrigger value="employees">Работники</TabsTrigger>
          <TabsTrigger value="departments">Подразделения</TabsTrigger>
          <TabsTrigger value="import">Импорт</TabsTrigger>
        </TabsList>
        <TabsContent value="employees" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Новый работник</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3 sm:flex-row sm:items-end">
              <div className="flex flex-1 flex-col gap-1">
                <Label htmlFor="emp-name">ФИО</Label>
                <Input
                  id="emp-name"
                  value={newEmpName}
                  onChange={(e) => setNewEmpName(e.target.value)}
                />
              </div>
              <div className="flex flex-1 flex-col gap-1">
                <Label htmlFor="emp-position">Должность</Label>
                <Input
                  id="emp-position"
                  value={newEmpPosition}
                  onChange={(e) => setNewEmpPosition(e.target.value)}
                />
              </div>
              <div className="flex flex-1 flex-col gap-1">
                <Label htmlFor="emp-department">Подразделение</Label>
                <select
                  id="emp-department"
                  className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                  value={newEmpDepartmentId}
                  onChange={(e) => setNewEmpDepartmentId(e.target.value)}
                >
                  <option value="">Без подразделения</option>
                  {(departmentsQuery.data ?? []).map((dept) => (
                    <option key={dept.id} value={dept.id}>
                      {dept.name}
                    </option>
                  ))}
                </select>
              </div>
              <Button
                type="button"
                disabled={!newEmpName.trim() || createEmpMutation.isPending}
                onClick={() => createEmpMutation.mutate()}
              >
                Добавить
              </Button>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2">
              <div className="flex flex-col gap-1">
                <CardTitle className="text-base">Реестр</CardTitle>
                <CardDescription>
                  Журнал инструктажей собирается из реестра: ФИО и должность.
                </CardDescription>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button
                  type="button"
                  variant="outline"
                  disabled={journalMutation.isPending}
                  onClick={() => journalMutation.mutate()}
                >
                  Журнал инструктажей
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setIncludeArchived((v) => !v)}
                >
                  {includeArchived ? 'Скрыть архив' : 'Показать архив'}
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <QueryState
                isLoading={employeesQuery.isLoading}
                error={employeesQuery.error}
                isEmpty={(employeesQuery.data?.length ?? 0) === 0}
                emptyTitle="Работников пока нет"
                emptyDescription="Добавьте вручную или выполните импорт."
              >
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>ФИО</TableHead>
                      <TableHead>Должность</TableHead>
                      <TableHead>Подразделение</TableHead>
                      <TableHead className="text-right">Действия</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {employeesQuery.data?.map((emp, index) => (
                      <MotionTableRow key={emp.id} index={index}>
                        <TableCell>
                          <div className="flex flex-col gap-1">
                            <span>{emp.full_name}</span>
                            {emp.duplicate_warning ? (
                              <Badge variant="secondary">Возможный дубликат</Badge>
                            ) : null}
                            {emp.archived ? <Badge variant="outline">Архив</Badge> : null}
                          </div>
                        </TableCell>
                        <TableCell>{emp.position_title || '—'}</TableCell>
                        <TableCell>
                          {(departmentsQuery.data ?? []).length === 0 ? (
                            emp.department_id
                              ? (deptNameById.get(emp.department_id) ?? emp.department_id)
                              : '—'
                          ) : (
                            <select
                              aria-label={`Подразделение: ${emp.full_name}`}
                              className="h-10 max-w-56 rounded-lg border border-input bg-background px-3 text-sm"
                              value={emp.department_id ?? ''}
                              disabled={assignDepartmentMutation.isPending}
                              onChange={(event) => {
                                const departmentId = event.target.value
                                if (!departmentId || departmentId === (emp.department_id ?? '')) return
                                assignDepartmentMutation.mutate({ id: emp.id, departmentId })
                              }}
                            >
                              <option value="" disabled={Boolean(emp.department_id)}>
                                Без подразделения
                              </option>
                              {(departmentsQuery.data ?? []).map((dept) => (
                                <option key={dept.id} value={dept.id}>
                                  {dept.name}
                                </option>
                              ))}
                            </select>
                          )}
                        </TableCell>
                        <TableCell className="text-right">
                          <form
                            className="inline-flex flex-wrap justify-end gap-2"
                            onSubmit={(e) => e.preventDefault()}
                          >
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() => checkEligibility(emp.id)}
                            >
                              Допуск к обучению
                            </Button>
                            <Button
                              type="button"
                              variant="ghost"
                              size="sm"
                              onClick={() =>
                                archiveMutation.mutate({
                                  id: emp.id,
                                  archived: !emp.archived,
                                })
                              }
                            >
                              {emp.archived ? 'Вернуть' : 'В архив'}
                            </Button>
                          </form>
                        </TableCell>
                      </MotionTableRow>
                    ))}
                  </TableBody>
                </Table>
              </QueryState>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Проверка допуска к обучению</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <div className="flex flex-col gap-1 sm:max-w-xs">
                <Label htmlFor="eligibility-date">Дата обучения</Label>
                <Input
                  id="eligibility-date"
                  type="date"
                  value={eligibilityDate}
                  onChange={(e) => setEligibilityDate(e.target.value)}
                />
              </div>
              {eligibilityEmpId && eligibilityResult ? (
                <Alert>
                  <AlertDescription>{eligibilityResult}</AlertDescription>
                </Alert>
              ) : null}
              {eligibilityError ? (
                <Alert variant="destructive">
                  <AlertDescription>{eligibilityError}</AlertDescription>
                </Alert>
              ) : null}
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="departments" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Новое подразделение</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-3 sm:flex-row sm:items-end">
              <div className="flex flex-1 flex-col gap-1">
                <Label htmlFor="dept-name">Название</Label>
                <Input
                  id="dept-name"
                  value={newDeptName}
                  onChange={(e) => setNewDeptName(e.target.value)}
                />
              </div>
              <Button
                type="button"
                disabled={!newDeptName.trim() || createDeptMutation.isPending}
                onClick={() => createDeptMutation.mutate()}
              >
                Создать
              </Button>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Подразделения</CardTitle>
            </CardHeader>
            <CardContent>
              <QueryState
                isLoading={departmentsQuery.isLoading}
                error={departmentsQuery.error}
                isEmpty={(departmentsQuery.data?.length ?? 0) === 0}
                emptyTitle="Подразделений нет"
                emptyDescription="Добавьте цех, участок или службу — затем привяжите к ним работников."
              >
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Название</TableHead>
                      <TableHead className="text-right">Действия</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {departmentsQuery.data?.map((dept, index) => (
                      <MotionTableRow key={dept.id} index={index}>
                        <TableCell>{dept.name}</TableCell>
                        <TableCell className="text-right">
                          <Button
                            type="button"
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setEditDeptId(dept.id)
                              setEditDeptName(dept.name)
                            }}
                          >
                            Переименовать
                          </Button>
                        </TableCell>
                      </MotionTableRow>
                    ))}
                  </TableBody>
                </Table>
              </QueryState>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="import" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Импорт работников</CardTitle>
              <CardDescription>
                Если в файле есть ФИО, работники появляются в реестре. Должность и подразделение
                сохраняются, когда они есть в разборе файла.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <div className="flex flex-col gap-1">
                <Label htmlFor="import-type">Откуда брать список</Label>
                <select
                  id="import-type"
                  className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                  value={importType}
                  onChange={(e) => setImportType(e.target.value as OrgImportType)}
                >
                  <option value="zup_employees">Выгрузка из 1С:ЗУП</option>
                  <option value="employees_excel">Таблица Excel</option>
                </select>
              </div>
              <div className="flex flex-col gap-1">
                <Label htmlFor="import-title">Название задачи</Label>
                <Input
                  id="import-title"
                  value={importTitle}
                  onChange={(e) => setImportTitle(e.target.value)}
                />
              </div>
              <div className="flex flex-col gap-1">
                <Label htmlFor="import-file">Файл</Label>
                <Input
                  id="import-file"
                  type="file"
                  onChange={(e) => setImportFile(e.target.files?.[0] ?? null)}
                />
              </div>
              {importActionError ? (
                <Alert variant="destructive">
                  <AlertDescription>{importActionError}</AlertDescription>
                </Alert>
              ) : null}
              <Button type="button" onClick={() => void runImport()}>
                Запустить импорт
              </Button>
              {importJobId ? (
                <QueryState
                  isLoading={importJobQuery.isLoading && !importJobQuery.data}
                  error={importJobQuery.error}
                >
                  {importJobQuery.data ? (
                    <Alert>
                      <AlertDescription>
                        Задача импорта создана. Состояние:{' '}
                        <strong>{statusLabel(importJobQuery.data.status)}</strong>. Источник:{' '}
                        {importTypeLabel(importJobQuery.data.import_type)}.
                        {typeof importJobQuery.data.payload?.rows_count === 'number'
                          ? ` Распознано строк: ${importJobQuery.data.payload.rows_count}.`
                          : ''}
                        {importRegistryNote(importJobQuery.data.payload)}
                      </AlertDescription>
                    </Alert>
                  ) : null}
                </QueryState>
              ) : null}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
      <Dialog open={Boolean(editDeptId)} onOpenChange={(open) => !open && setEditDeptId(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Переименовать подразделение</DialogTitle>
          </DialogHeader>
          <Input value={editDeptName} onChange={(e) => setEditDeptName(e.target.value)} />
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setEditDeptId(null)}>
              Отмена
            </Button>
            <Button
              type="button"
              disabled={!editDeptName.trim() || patchDeptMutation.isPending}
              onClick={() =>
                editDeptId &&
                patchDeptMutation.mutate({ id: editDeptId, name: editDeptName.trim() })
              }
            >
              Сохранить
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
    </ModuleAccessGate>
  )
}