import { useState } from 'react'

import type { SubscriptionMe } from '@/entities/subscription'
import { useEquipment } from '@/features/equipment'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleCabinetShell } from '@/features/module-access/ui/module-cabinet-shell'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { Textarea } from '@/shared/ui/textarea'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard, MotionTableRow } from '@/shared/ui/visual-states'

type Props = {
  orgId: string
  subscription?: SubscriptionMe
}

export function M21EquipmentPage({ orgId, subscription }: Props) {
  const [title, setTitle] = useState('')
  const [inventory, setInventory] = useState('')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [qrUrl, setQrUrl] = useState<string | null>(null)
  const [comment, setComment] = useState('')

  const { equipmentQuery, create, qr, inspection, wordMutation, excelMutation } = useEquipment({
    orgId,
    title,
    inventory,
    comment,
    onCreated: () => {
      setTitle('')
      setInventory('')
    },
    onQrReady: setQrUrl,
    onInspected: () => setComment(''),
  })

  const selected = equipmentQuery.data?.find((u) => u.id === selectedId)
  const nextDue =
    selected?.payload && typeof selected.payload.next_inspection_due === 'string'
      ? selected.payload.next_inspection_due
      : null

  return (
    <ModuleCabinetShell
      code="M21"
      orgId={orgId}
      subscription={subscription}
      moduleForbidden={equipmentQuery.moduleForbidden}
      isLoading={equipmentQuery.isLoading}
    >
      <p className="text-sm text-muted-foreground">
        Реестр оборудования: QR-бирка для публичного просмотра и запись планового осмотра.
      </p>

      <Card>
        <CardHeader>
          <CardTitle>Новая единица оборудования</CardTitle>
          <CardDescription>Добавьте позицию и выпустите QR-бирку для публичного просмотра.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
          <Input
            className="max-w-xs"
            placeholder="Наименование"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <Input
            className="max-w-xs"
            placeholder="Инв. №"
            value={inventory}
            onChange={(e) => setInventory(e.target.value)}
          />
          <Button
            type="button"
            disabled={!title.trim() || create.isPending}
            onClick={() => create.mutate()}
          >
            Добавить единицу
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Реестр оборудования</CardTitle>
          <CardDescription>{equipmentQuery.data?.length ?? 0} единиц на обслуживании</CardDescription>
        </CardHeader>
        <CardContent>
          {(equipmentQuery.data?.length ?? 0) === 0 ? (
            <EmptyStateCard
              title="Оборудования пока нет"
              description="Заполните наименование и инв. № в форме «Новая единица оборудования» выше и нажмите «Добавить единицу»."
            />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Наименование</TableHead>
                  <TableHead>Инв. №</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead className="w-56" />
                </TableRow>
              </TableHeader>
              <TableBody>
                {(equipmentQuery.data ?? []).map((unit, index) => {
                  const inv =
                    unit.payload && typeof unit.payload.inventory_number === 'string'
                      ? unit.payload.inventory_number
                      : '—'
                  return (
                    <MotionTableRow key={unit.id} index={index}>
                      <TableCell className="font-medium">{unit.title}</TableCell>
                      <TableCell>{inv}</TableCell>
                      <TableCell>
                        <Badge variant="secondary">{statusLabel(unit.status)}</Badge>
                      </TableCell>
                      <TableCell className="flex flex-wrap justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant={selectedId === unit.id ? 'secondary' : 'outline'}
                          onClick={() => {
                            setSelectedId(unit.id)
                            setQrUrl(null)
                          }}
                        >
                          Выбрать
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={qr.isPending}
                          onClick={() => qr.mutate(unit.id)}
                        >
                          QR / ссылка
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={wordMutation.isPending}
                          onClick={() => wordMutation.mutate(unit.id)}
                        >
                          Скачать документ
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={excelMutation.isPending}
                          onClick={() => excelMutation.mutate(unit.id)}
                        >
                          Скачать таблицу
                        </Button>
                      </TableCell>
                    </MotionTableRow>
                  )
                })}
              </TableBody>
            </Table>
          )}
          {(equipmentQuery.data?.length ?? 0) > 0 ? <GeneratedFileNote /> : null}
        </CardContent>
      </Card>

      {qrUrl ? (
        <Alert>
          <AlertTitle>Публичная страница бирки</AlertTitle>
          <AlertDescription className="break-all">
            {qrUrl}
            <div className="mt-2">
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => void navigator.clipboard.writeText(qrUrl)}
              >
                Скопировать
              </Button>
            </div>
          </AlertDescription>
        </Alert>
      ) : null}

      {selected ? (
        <Card>
          <CardHeader>
            <CardTitle>Осмотр: {selected.title}</CardTitle>
            {nextDue ? <CardDescription>Следующий срок: {nextDue}</CardDescription> : null}
          </CardHeader>
          <CardContent className="flex flex-col gap-3">
            <div className="flex flex-col gap-2">
              <Label htmlFor="insp-comment">Комментарий к осмотру</Label>
              <Textarea
                id="insp-comment"
                rows={2}
                value={comment}
                onChange={(e) => setComment(e.target.value)}
              />
            </div>
            <Button
              type="button"
              disabled={inspection.isPending}
              onClick={() => inspection.mutate(selected.id)}
            >
              Записать осмотр
            </Button>
            {inspection.data ? (
              <p className="text-sm text-muted-foreground">
                Записей в карточке: {inspection.data.inspection_count}, следующий срок:{' '}
                {inspection.data.next_inspection_due}
              </p>
            ) : null}
          </CardContent>
        </Card>
      ) : null}
    </ModuleCabinetShell>
  )
}