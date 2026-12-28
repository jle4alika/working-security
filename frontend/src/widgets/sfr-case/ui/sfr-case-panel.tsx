import { useState } from 'react'

import type { SfrCalculationMode, SfrTransfer } from '@/entities/sfr'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { AugustDeadlineBanner, CostImportPanel, useSfrCase } from '@/features/sfr-case'
import { formatKopecks } from '@/shared/lib/format-money'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { OptionsSelect } from '@/shared/ui/options-select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { EmptyStateCard } from '@/shared/ui/visual-states'

type SfrModulePageProps = {
  orgId: string
}

const MODE_OPTIONS: { value: SfrCalculationMode; label: string }[] = [
  { value: 'rate_20', label: '20% от ФОТ' },
  { value: 'rate_30', label: '30% от ФОТ' },
  { value: 'three_year', label: 'Трёхлетний режим (20%)' },
]

export function SfrModulePage({ orgId }: SfrModulePageProps) {
  const currentYear = new Date().getFullYear()
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null)
  const [newTitle, setNewTitle] = useState(`Возмещение СФР ${currentYear}`)
  const [fiscalYear, setFiscalYear] = useState(currentYear)
  const [calculationMode, setCalculationMode] = useState<SfrCalculationMode>('rate_20')
  const [payrollRub, setPayrollRub] = useState('')
  const {
    casesQuery,
    transfersQuery,
    activeCaseId,
    selectedCase,
    reportDeadline,
    summary,
    refreshCase,
    createMutation,
    patchMutation,
    exportWordMutation,
    exportExcelMutation,
  } = useSfrCase({
    orgId,
    selectedCaseId,
    setSelectedCaseId,
    newTitle,
    fiscalYear,
    calculationMode,
    payrollRub,
  })

  return (
    <div className="flex flex-col gap-4">
      <Alert>
        <AlertTitle>Без отправки в фонд</AlertTitle>
        <AlertDescription>
          Приложение формирует заявление, план мероприятий и отчёт в файлах. Автоматическая отправка
          в СФР не выполняется — вы сами передаёте документы в фонд.
        </AlertDescription>
      </Alert>

      <ModuleAccessGate
        orgId={orgId}
        error={casesQuery.error}
        isLoading={casesQuery.isLoading}
        title="Возмещение из СФР"
      >
          <div className="flex flex-col gap-4">
            <Card>
              <CardHeader>
                <CardTitle>Кейсы по годам</CardTitle>
                <CardDescription>История заявок на возмещение</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col gap-3">
                {casesQuery.data && casesQuery.data.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {casesQuery.data.map((item) => (
                      <Button
                        key={item.id}
                        type="button"
                        size="sm"
                        variant={item.id === activeCaseId ? 'default' : 'outline'}
                        onClick={() => setSelectedCaseId(item.id)}
                      >
                        {item.title}
                      </Button>
                    ))}
                  </div>
                ) : (
                  <EmptyStateCard
                    title="Кейсов пока нет"
                    description="Заполните форму «Новый кейс» ниже и нажмите «Создать кейс»."
                  />
                )}

                <CreateCaseForm
                  newTitle={newTitle}
                  setNewTitle={setNewTitle}
                  fiscalYear={fiscalYear}
                  setFiscalYear={setFiscalYear}
                  calculationMode={calculationMode}
                  setCalculationMode={setCalculationMode}
                  payrollRub={payrollRub}
                  setPayrollRub={setPayrollRub}
                  pending={createMutation.isPending}
                  onCreate={() => createMutation.mutate()}
                />
              </CardContent>
            </Card>

            {activeCaseId && selectedCase ? (
              <>
                <AugustDeadlineBanner reportDeadline={reportDeadline} />
                {!reportDeadline ? (
                  <p className="text-sm text-muted-foreground">
                    Дату сдачи отчёта видно сразу после создания заявки; в общем списке кейсов она не показывается.
                  </p>
                ) : null}

                <Card>
                  <CardHeader>
                    <CardTitle>Режим расчёта</CardTitle>
                    <CardDescription>{selectedCase.title}</CardDescription>
                  </CardHeader>
                  <CardContent className="flex flex-col gap-3">
                    <div className="flex flex-wrap gap-2">
                      {MODE_OPTIONS.map((mode) => (
                        <Button
                          key={mode.value}
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={patchMutation.isPending}
                          onClick={() =>
                            patchMutation.mutate({ calculation_mode: mode.value })
                          }
                        >
                          {mode.label}
                        </Button>
                      ))}
                    </div>
                    {summary ? (
                      <LimitSummary summary={summary} />
                    ) : (
                      <p className="text-sm text-muted-foreground">Нет данных по расчёту</p>
                    )}
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Переносы затрат</CardTitle>
                  </CardHeader>
                  <CardContent className="grid gap-6 lg:grid-cols-2">
                    <CostImportPanel orgId={orgId} caseId={activeCaseId} onUpdated={refreshCase} />
                    <TransfersTable transfers={transfersQuery.data ?? []} />
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Документы</CardTitle>
                    <CardDescription>Заявление (Word) и отчёт использования (Excel)</CardDescription>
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
              </>
            ) : null}
          </div>
      </ModuleAccessGate>
    </div>
  )
}

function CreateCaseForm(props: {
  newTitle: string
  setNewTitle: (v: string) => void
  fiscalYear: number
  setFiscalYear: (v: number) => void
  calculationMode: SfrCalculationMode
  setCalculationMode: (v: SfrCalculationMode) => void
  payrollRub: string
  setPayrollRub: (v: string) => void
  pending: boolean
  onCreate: () => void
}) {
  return (
    <div className="flex flex-col gap-2 border-t pt-4">
      <p className="text-sm font-medium">Новый кейс</p>
      <Label htmlFor="sfr-title">Название</Label>
      <Input
        id="sfr-title"
        value={props.newTitle}
        onChange={(e) => props.setNewTitle(e.target.value)}
      />
      <Label htmlFor="sfr-year">Отчётный год</Label>
      <Input
        id="sfr-year"
        type="number"
        value={props.fiscalYear}
        onChange={(e) => props.setFiscalYear(Number.parseInt(e.target.value, 10))}
      />
      <Label htmlFor="sfr-mode">Как считать лимит</Label>
      <OptionsSelect
        id="sfr-mode"
        value={props.calculationMode}
        onValueChange={(value) => props.setCalculationMode(value as SfrCalculationMode)}
        options={MODE_OPTIONS.map((mode) => ({
          value: mode.value,
          label: mode.label,
        }))}
      />
      <Label htmlFor="sfr-payroll">Фонд оплаты труда за год, ₽</Label>
      <Input
        id="sfr-payroll"
        value={props.payrollRub}
        onChange={(e) => props.setPayrollRub(e.target.value)}
      />
      <Button type="button" disabled={props.pending} onClick={props.onCreate}>
        Создать кейс
      </Button>
    </div>
  )
}

function LimitSummary({
  summary,
}: {
  summary: {
    calculated_limit_kopecks: number
    used_amount_kopecks: number
    remaining_kopecks: number
    limit_exceeded: boolean
    warning: string
  }
}) {
  return (
    <div className="flex flex-col gap-2 text-sm">
      <div className="flex flex-wrap items-center gap-2">
        <span>Лимит: {formatKopecks(summary.calculated_limit_kopecks)}</span>
        <span>Использовано: {formatKopecks(summary.used_amount_kopecks)}</span>
        <span>Остаток: {formatKopecks(summary.remaining_kopecks)}</span>
        {summary.limit_exceeded ? (
          <Badge variant="destructive">{summary.warning || 'Превышен лимит'}</Badge>
        ) : null}
      </div>
    </div>
  )
}

function TransfersTable({
  transfers,
}: {
  transfers: SfrTransfer[]
}) {
  if (transfers.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        Переносов пока нет. Укажите источник затрат, сумму и добавьте строку.
      </p>
    )
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Модуль</TableHead>
          <TableHead>Сумма</TableHead>
          <TableHead>Комментарий</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {transfers.map((transfer) => (
          <TableRow key={transfer.id}>
            <TableCell>{transfer.source_module}</TableCell>
            <TableCell className="tabular-nums">
              {formatKopecks(transfer.amount_kopecks)}
            </TableCell>
            <TableCell>{transfer.note || '—'}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}