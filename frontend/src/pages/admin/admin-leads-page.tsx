import { useState } from 'react'

import { type AdminLeadConnection, type LeadStatus } from '@/entities/admin'
import { useAdminLeads } from '@/features/admin/hooks/use-admin-leads'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { WriteForbiddenAlert } from '@/features/admin/ui/write-forbidden-alert'
import { ApiError } from '@/shared/api/client'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { EmptyStateCard, ListSkeletonCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

const STATUS_OPTIONS: { value: LeadStatus; label: string }[] = [
  { value: 'new', label: 'Новая' },
  { value: 'in_progress', label: 'В работе' },
  { value: 'approved', label: 'Одобрена' },
  { value: 'rejected', label: 'Отклонена' },
]

function connectionSummary(row: AdminLeadConnection): string {
  const org = row.organization_name?.trim()
  const tariff = row.tariff_preset?.trim()
  const parts = [org, tariff ? `тариф ${tariff}` : 'без тарифа']
  return parts.filter(Boolean).join(' · ')
}

function statusLabel(status: string) {
  return STATUS_OPTIONS.find((o) => o.value === status)?.label ?? status
}

type LeadRowProps = {
  id: string
  email: string
  status: string
  extra: string
  index: number
  canWrite: boolean
  onSave: (id: string, status: LeadStatus) => Promise<void>
}

function LeadRow({ id, email, status, extra, index, canWrite, onSave }: LeadRowProps) {
  const [draft, setDraft] = useState<LeadStatus>(status as LeadStatus)
  const [forbidden, setForbidden] = useState(false)
  const [saving, setSaving] = useState(false)

  return (
    <MotionTableRow index={index}>
      <TableCell className="font-mono text-sm">{id.slice(0, 8)}…</TableCell>
      <TableCell>{email}</TableCell>
      <TableCell>{extra}</TableCell>
      <TableCell>
        {canWrite ? (
          <div className="flex flex-col gap-2">
            <Select value={draft} onValueChange={(next) => setDraft(next as LeadStatus)}>
              <SelectTrigger className="w-full min-w-[10rem]" aria-label="Статус заявки">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {STATUS_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {forbidden ? <WriteForbiddenAlert /> : null}
            <Button
              type="button"
              size="sm"
              disabled={saving || draft === status}
              onClick={async () => {
                setSaving(true)
                setForbidden(false)
                try {
                  await onSave(id, draft)
                } catch (error) {
                  if (error instanceof ApiError && error.status === 403) {
                    setForbidden(true)
                  }
                } finally {
                  setSaving(false)
                }
              }}
            >
              Сохранить статус
            </Button>
          </div>
        ) : (
          <Badge variant="outline">{statusLabel(status)}</Badge>
        )}
      </TableCell>
    </MotionTableRow>
  )
}

export function AdminLeadsPage() {
  const { data: user } = useCurrentUser()
  const canWrite = Boolean(user?.is_superuser)
  const { leads, patchConn, patchSpec } = useAdminLeads()

  if (leads.isLoading) {
    return <ListSkeletonCard title="Заявки с публичной витрины" rows={5} />
  }

  if (leads.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Ошибка загрузки заявок</AlertTitle>
        <AlertDescription>
          <UserFacingError error={leads.error} fallback="Не удалось загрузить заявки. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  const data = leads.data
  if (!data) {
    return null
  }

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="text-xl font-semibold">Заявки</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Подключение подписки и заявки на специальный тариф с публичной витрины.
        </p>
        {!canWrite ? (
          <div className="mt-4">
            <WriteForbiddenAlert />
          </div>
        ) : null}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Подключение</CardTitle>
          <CardDescription>{data.connection.length} заявок на доступ к подписке</CardDescription>
        </CardHeader>
        <CardContent>
          {data.connection.length === 0 ? (
            <EmptyStateCard title="Заявок нет" description="Новые обращения появятся здесь после отправки формы." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>E-mail</TableHead>
                  <TableHead>Организация и тариф</TableHead>
                  <TableHead>Статус</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.connection.map((row, index) => (
                  <LeadRow
                    key={row.id}
                    id={row.id}
                    email={row.email}
                    status={row.status}
                    extra={connectionSummary(row)}
                    index={index}
                    canWrite={canWrite}
                    onSave={async (id, status) => {
                      await patchConn.mutateAsync({ id, status })
                    }}
                  />
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Специальный тариф</CardTitle>
          <CardDescription>{data.special_tariff.length} заявок с основанием льготы</CardDescription>
        </CardHeader>
        <CardContent>
          {data.special_tariff.length === 0 ? (
            <EmptyStateCard title="Заявок нет" description="Список заполнится после заявок на специальный тариф." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>E-mail</TableHead>
                  <TableHead>Основание</TableHead>
                  <TableHead>Статус</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.special_tariff.map((row, index) => (
                  <LeadRow
                    key={row.id}
                    id={row.id}
                    email={row.email}
                    status={row.status}
                    extra={row.basis_type}
                    index={index}
                    canWrite={canWrite}
                    onSave={async (id, status) => {
                      await patchSpec.mutateAsync({ id, status })
                    }}
                  />
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}