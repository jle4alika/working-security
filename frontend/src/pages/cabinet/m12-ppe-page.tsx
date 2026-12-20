import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePpe } from '@/features/ppe'
import { readableError } from '@/shared/lib/ru-labels'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/field'
import { Input } from '@/shared/ui/input'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard } from '@/shared/ui/visual-states'

export function M12PpePage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const orgId = orgIdParam ?? ''
  const [etnQuery, setEtnQuery] = useState('')
  const [etnCode, setEtnCode] = useState('')
  const [newTitle, setNewTitle] = useState('Выдача СИЗ')
  const [riskCardId, setRiskCardId] = useState('')
  const [employeeId, setEmployeeId] = useState('')
  const [wearDays, setWearDays] = useState('365')
  const [sizeLabel, setSizeLabel] = useState('')

  const {
    issuesQuery,
    overdueQuery,
    etnSearchQuery,
    employeesQuery,
    riskCardsQuery,
    createMutation,
    fromRiskMutation,
    wordMutation,
    excelMutation,
  } = usePpe({
    orgId,
    etnQuery,
    etnCode,
    newTitle,
  })

  return (
    <ModuleAccessGate orgId={orgId} error={issuesQuery.error} isLoading={issuesQuery.isLoading} title="Средства индивидуальной защиты">
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold tracking-tight">M12 — Средства индивидуальной защиты</h1>
          <p className="text-sm text-muted-foreground">
            Нормы ЕТН №767н, выдачи и контроль просроченной замены.
          </p>
        </div>

        <Tabs defaultValue="issues">
          <TabsList>
            <TabsTrigger value="issues">Выдачи</TabsTrigger>
            <TabsTrigger value="etn">Поиск ЕТН</TabsTrigger>
            <TabsTrigger value="overdue">
              Просрочки
              {(overdueQuery.data?.count ?? 0) > 0 ? ` (${overdueQuery.data?.count})` : ''}
            </TabsTrigger>
          </TabsList>

          <TabsContent value="issues">
            <Card>
              <CardHeader>
                <CardTitle>Реестр выдач</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-col gap-4">
                <FieldGroup>
                  <Field>
                    <FieldLabel htmlFor="ppe-title">Описание выдачи</FieldLabel>
                    <Input id="ppe-title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
                  </Field>
                  {etnCode ? (
                    <p className="text-sm text-muted-foreground">Код профессии ЕТН: {etnCode}</p>
                  ) : (
                    <p className="text-sm text-muted-foreground">
                      Код профессии можно выбрать на вкладке «Поиск ЕТН». Без выбора запись сохранится без кода.
                    </p>
                  )}
                  <Button
                    type="button"
                    disabled={!newTitle.trim() || createMutation.isPending}
                    onClick={() => createMutation.mutate()}
                  >
                    Добавить запись
                  </Button>
                  <Field>
                    <FieldLabel htmlFor="ppe-risk">Карта риска</FieldLabel>
                    <select
                      id="ppe-risk"
                      className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                      value={riskCardId}
                      onChange={(event) => setRiskCardId(event.target.value)}
                    >
                      <option value="">Выберите карту</option>
                      {riskCardsQuery.isError ? (
                        <option value="" disabled>
                          {readableError(riskCardsQuery.error, 'Карты риска сейчас недоступны')}
                        </option>
                      ) : null}
                      {(riskCardsQuery.data ?? []).map((card) => (
                        <option key={card.id} value={card.id}>
                          {card.title}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="ppe-employee">Работник</FieldLabel>
                    <select
                      id="ppe-employee"
                      className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                      value={employeeId}
                      onChange={(event) => setEmployeeId(event.target.value)}
                    >
                      <option value="">Выберите работника</option>
                      {(employeesQuery.data ?? []).map((employee) => (
                        <option key={employee.id} value={employee.id}>
                          {employee.full_name}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="ppe-wear">Срок носки, дней</FieldLabel>
                    <Input
                      id="ppe-wear"
                      type="number"
                      min={1}
                      max={3650}
                      value={wearDays}
                      onChange={(event) => setWearDays(event.target.value)}
                    />
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="ppe-size">Размер</FieldLabel>
                    <Input
                      id="ppe-size"
                      maxLength={32}
                      value={sizeLabel}
                      onChange={(event) => setSizeLabel(event.target.value)}
                    />
                  </Field>
                  <Button
                    type="button"
                    variant="outline"
                    disabled={!riskCardId || !employeeId || fromRiskMutation.isPending}
                    onClick={() => {
                      const days = Number(wearDays)
                      if (!Number.isInteger(days) || days < 1 || days > 3650) {
                        toast.error('Укажите срок носки от 1 до 3650 дней.')
                        return
                      }
                      fromRiskMutation.mutate({
                        riskCardId,
                        employeeId,
                        wearDays: days,
                        sizeLabel: sizeLabel.trim(),
                      })
                    }}
                  >
                    Создать выдачу по карте риска
                  </Button>
                </FieldGroup>
                {(issuesQuery.data ?? []).length === 0 ? (
                  <EmptyStateCard
                    title="Выдач пока нет"
                    description="Опишите выдачу и добавьте запись. Код профессии можно найти на вкладке «Поиск ЕТН»."
                  />
                ) : (
                <div className="flex flex-col gap-3">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Название</TableHead>
                      <TableHead>Код ЕТН</TableHead>
                      <TableHead>Замена до</TableHead>
                      <TableHead>Статус</TableHead>
                      <TableHead className="text-right">Выгрузка</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(issuesQuery.data ?? []).map((row) => (
                      <TableRow key={row.id}>
                        <TableCell>{row.title}</TableCell>
                        <TableCell>{row.etn_profession_code || row.ppe_norm_code || '—'}</TableCell>
                        <TableCell>{row.replacement_due_date ?? '—'}</TableCell>
                        <TableCell>
                          {row.replacement_overdue ? (
                            <Badge variant="destructive">Просрочена замена</Badge>
                          ) : (
                            <Badge variant="secondary">{statusLabel(row.status)}</Badge>
                          )}
                        </TableCell>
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
          </TabsContent>

          <TabsContent value="etn">
            <Card>
              <CardHeader>
                <CardTitle>Поиск профессии в ЕТН</CardTitle>
                <CardDescription>Введите не меньше двух букв профессии — покажем код из единых типовых норм.</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col gap-4">
                <Field>
                  <FieldLabel htmlFor="etn-q">Профессия</FieldLabel>
                  <Input id="etn-q" value={etnQuery} onChange={(e) => setEtnQuery(e.target.value)} />
                </Field>
                {(etnSearchQuery.data?.items ?? []).length === 0 ? (
                  <EmptyStateCard
                    title={etnQuery.trim().length < 2 ? 'Введите профессию' : 'Ничего не найдено'}
                    description={
                      etnQuery.trim().length < 2
                        ? 'Нужно не меньше двух букв, чтобы показать коды единых типовых норм.'
                        : 'Проверьте написание или выберите другую формулировку.'
                    }
                  />
                ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Код</TableHead>
                      <TableHead>Название</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(etnSearchQuery.data?.items ?? []).map((item) => (
                      <TableRow
                        key={item.code}
                        className="cursor-pointer"
                        data-state={etnCode === item.code ? 'selected' : undefined}
                        onClick={() => setEtnCode(item.code)}
                      >
                        <TableCell>{item.code}</TableCell>
                        <TableCell>{item.title}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="overdue">
            <Card>
              <CardHeader>
                <CardTitle>Просроченная замена</CardTitle>
                <CardDescription>{overdueQuery.data?.count ?? 0} позиций</CardDescription>
              </CardHeader>
              <CardContent>
                {(overdueQuery.data?.items ?? []).length === 0 ? (
                  <EmptyStateCard
                    title="Просрочек нет"
                    description="Замены с истёкшим сроком появятся в этом списке."
                  />
                ) : (
                <div className="flex flex-col gap-3">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>СИЗ</TableHead>
                      <TableHead>Срок замены</TableHead>
                      <TableHead className="text-right">Выгрузка</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(overdueQuery.data?.items ?? []).map((row) => (
                      <TableRow key={row.id}>
                        <TableCell>{row.title}</TableCell>
                        <TableCell>{row.replacement_due_date}</TableCell>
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
          </TabsContent>
        </Tabs>
      </div>
    </ModuleAccessGate>
  )
}