import { type ReactNode, useState } from 'react'

import type { BudgetTk225Comparison, OtBudgetLine, OtPlanItem, PlanItemStatus } from '@/entities/ot-plan'
import { planItemStatusLabel, planSourceTypeLabel } from '@/entities/ot-plan'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { BudgetRuleIndicator, SourceTraceDrawer, useOtPlan } from '@/features/ot-plan'
import { formatKopecks } from '@/shared/lib/format-money'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ModuleRequestState } from '@/shared/ui/module-request-state'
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

type OtPlanModulePageProps = {
  orgId: string
}

const STATUS_OPTIONS: PlanItemStatus[] = ['planned', 'in_progress', 'done', 'cancelled']

export function OtPlanModulePage({ orgId }: OtPlanModulePageProps) {
  const currentYear = new Date().getFullYear()
  const [planYear, setPlanYear] = useState(currentYear)
  const [planTitle, setPlanTitle] = useState(`План мероприятий ${currentYear}`)
  const [newItemTitle, setNewItemTitle] = useState('')
  const [budgetCategory, setBudgetCategory] = useState('Охрана труда')
  const [budgetPlanned, setBudgetPlanned] = useState('')
  const [payrollInput, setPayrollInput] = useState('')
  const [tkComparison, setTkComparison] = useState<BudgetTk225Comparison | undefined>()
  const [traceItem, setTraceItem] = useState<OtPlanItem | null>(null)
  const {
    planQuery,
    budgetQuery,
    forbidden,
    planMissing,
    createPlanMutation,
    collectMutation,
    addItemMutation,
    patchItemMutation,
    budgetMutation,
    compareMutation,
    exportWordMutation,
    exportExcelMutation,
  } = useOtPlan({
    orgId,
    planYear,
    planTitle,
    newItemTitle,
    setNewItemTitle,
    budgetCategory,
    budgetPlanned,
    payrollInput,
    setTkComparison,
  })

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={planQuery.error}
      isLoading={planQuery.isLoading}
      title="План мероприятий и бюджет"
    >
    <ModuleRequestState
      isLoading={planQuery.isLoading}
      error={forbidden || planMissing ? null : planQuery.error}
    >
      {forbidden ? (
        <p className="text-sm text-muted-foreground">
          Раздел не входит в текущий тариф. Откройте «Тариф и оплата» и подключите план мероприятий.
        </p>
      ) : planMissing ? (
        <Card>
          <CardHeader>
            <CardTitle>Годовой план мероприятий</CardTitle>
            <CardDescription>
              Плана на {planYear} год ещё нет. Укажите название и нажмите «Создать план».
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 max-w-md">
            <div>
              <Label htmlFor="plan-year-create">Год</Label>
              <Input
                id="plan-year-create"
                type="number"
                value={planYear}
                onChange={(e) => setPlanYear(Number.parseInt(e.target.value, 10))}
              />
            </div>
            <div>
              <Label htmlFor="plan-title">Название</Label>
              <Input
                id="plan-title"
                value={planTitle}
                onChange={(e) => setPlanTitle(e.target.value)}
              />
            </div>
            <Button
              type="button"
              disabled={createPlanMutation.isPending}
              onClick={() => createPlanMutation.mutate()}
            >
              Создать план
            </Button>
          </CardContent>
        </Card>
      ) : planQuery.data ? (
        <Tabs defaultValue="plan">
          <TabsList className="flex flex-wrap h-auto">
            <TabsTrigger value="plan">План {planQuery.data.plan_year}</TabsTrigger>
            <TabsTrigger value="budget">Бюджет</TabsTrigger>
            <TabsTrigger value="documents">Документы</TabsTrigger>
          </TabsList>

          <TabsContent value="plan" className="mt-4 flex flex-col gap-4">
            <Card>
              <CardHeader>
                <CardTitle>{planQuery.data.title}</CardTitle>
                <CardDescription>Пункты из источников и вручную</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col gap-3">
                <div className="flex flex-wrap gap-2">
                  <Button
                    type="button"
                    variant="secondary"
                    disabled={collectMutation.isPending}
                    onClick={() => collectMutation.mutate()}
                  >
                    Собрать из модулей
                  </Button>
                </div>
                <FormRow>
                  <Input
                    placeholder="Новый пункт вручную"
                    value={newItemTitle}
                    onChange={(e) => setNewItemTitle(e.target.value)}
                  />
                  <Button
                    type="button"
                    disabled={!newItemTitle.trim() || addItemMutation.isPending}
                    onClick={() => addItemMutation.mutate()}
                  >
                    Добавить
                  </Button>
                </FormRow>
                <PlanItemsTable
                  items={planQuery.data.items ?? []}
                  onStatusChange={(itemId, status) =>
                    patchItemMutation.mutate({ itemId, status })
                  }
                  onTrace={setTraceItem}
                />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="budget" className="mt-4 flex flex-col gap-4">
            <Card>
              <CardHeader>
                <CardTitle>Бюджет плана</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-col gap-4">
                <BudgetLinesTable lines={budgetQuery.data ?? []} />
                <FormRow>
                  <Input
                    placeholder="Категория"
                    value={budgetCategory}
                    onChange={(e) => setBudgetCategory(e.target.value)}
                  />
                  <Input
                    placeholder="План, ₽"
                    value={budgetPlanned}
                    onChange={(e) => setBudgetPlanned(e.target.value)}
                  />
                  <Button
                    type="button"
                    disabled={budgetMutation.isPending}
                    onClick={() => budgetMutation.mutate()}
                  >
                    Сохранить строку
                  </Button>
                </FormRow>
                <FormRow>
                  <Input
                    placeholder="ФОТ, ₽"
                    value={payrollInput}
                    onChange={(e) => setPayrollInput(e.target.value)}
                  />
                  <Button
                    type="button"
                    variant="secondary"
                    disabled={compareMutation.isPending}
                    onClick={() => compareMutation.mutate()}
                  >
                    Сравнить с 0,2%
                  </Button>
                </FormRow>
                <BudgetRuleIndicator comparison={tkComparison} />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="documents" className="mt-4">
            <Card>
              <CardHeader>
                <CardTitle>Документы</CardTitle>
                <CardDescription>Приказ и план в Word / Excel</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col items-start gap-3">
                <div className="flex flex-wrap gap-2">
                  <Button
                    type="button"
                    disabled={exportWordMutation.isPending}
                    onClick={() => exportWordMutation.mutate()}
                  >
                    Word
                  </Button>
                  <Button
                    type="button"
                    variant="secondary"
                    disabled={exportExcelMutation.isPending}
                    onClick={() => exportExcelMutation.mutate()}
                  >
                    Excel
                  </Button>
                </div>
                <GeneratedFileNote />
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      ) : null}

      <SourceTraceDrawer
        item={traceItem}
        open={traceItem != null}
        onOpenChange={(open) => {
          if (!open) setTraceItem(null)
        }}
      />
    </ModuleRequestState>
    </ModuleAccessGate>
  )
}

function PlanItemsTable({
  items,
  onStatusChange,
  onTrace,
}: {
  items: OtPlanItem[]
  onStatusChange: (itemId: string, status: PlanItemStatus) => void
  onTrace: (item: OtPlanItem) => void
}) {
  if (items.length === 0) {
    return (
      <EmptyStateCard
        title="Пунктов плана пока нет"
        description="Нажмите «Собрать из модулей» или введите название вручную и «Добавить» выше."
      />
    )
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Пункт</TableHead>
          <TableHead>Источник</TableHead>
          <TableHead>Срок</TableHead>
          <TableHead>Статус</TableHead>
          <TableHead />
        </TableRow>
      </TableHeader>
      <TableBody>
        {items.map((item) => (
          <TableRow key={item.id}>
            <TableCell>{item.title}</TableCell>
            <TableCell>
              <Button type="button" variant="link" className="h-auto p-0" onClick={() => onTrace(item)}>
                {planSourceTypeLabel(item.source_type)}
              </Button>
            </TableCell>
            <TableCell className="tabular-nums">{item.due_date?.slice(0, 10) ?? '—'}</TableCell>
            <TableCell>
              <Badge variant="outline">{planItemStatusLabel(item.item_status)}</Badge>
            </TableCell>
            <TableCell>
              <div className="flex flex-wrap gap-1">
                {STATUS_OPTIONS.map((status) => (
                  <Button
                    key={status}
                    type="button"
                    size="sm"
                    variant={item.item_status === status ? 'default' : 'outline'}
                    onClick={() => onStatusChange(item.id, status)}
                  >
                    {planItemStatusLabel(status)}
                  </Button>
                ))}
              </div>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}

function BudgetLinesTable({
  lines,
}: {
  lines: OtBudgetLine[]
}) {
  if (lines.length === 0) {
    return <p className="text-sm text-muted-foreground">Нет данных</p>
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Категория</TableHead>
          <TableHead>План</TableHead>
          <TableHead>Факт</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {lines.map((line) => (
          <TableRow key={line.id}>
            <TableCell>{line.category}</TableCell>
            <TableCell className="tabular-nums">
              {formatKopecks(line.planned_amount_kopecks)}
            </TableCell>
            <TableCell className="tabular-nums">
              {formatKopecks(line.actual_amount_kopecks)}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}

function FormRow({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-center">{children}</div>
  )
}