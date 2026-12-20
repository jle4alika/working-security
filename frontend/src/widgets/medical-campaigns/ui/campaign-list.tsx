import { useState } from 'react'
import { useOutletContext } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { useMedicalCampaigns } from '@/features/medical-campaigns'
import { getModuleByCode } from '@/shared/config/modules'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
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
import { MotionTableRow } from '@/shared/ui/visual-states'

type CabinetContext = { orgId: string; subscription?: SubscriptionMe }

const WORKFLOW_LABELS: Record<string, string> = {
  draft: 'Черновик',
  active: 'Активна',
  closed: 'Завершена',
}

export function CampaignListPage() {
  const { orgId } = useOutletContext<CabinetContext>()
  const moduleMeta = getModuleByCode('M08')
  const [title, setTitle] = useState('')
  const [year, setYear] = useState(String(new Date().getFullYear()))
  const [previewCampaignId, setPreviewCampaignId] = useState<string | null>(null)
  const {
    campaignsQuery,
    eligibleQuery,
    createMutation,
    patchYearMutation,
    activateMutation,
    closeMutation,
    wordMutation,
    excelMutation,
  } = useMedicalCampaigns({ orgId, title, year, previewCampaignId, setTitle })

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={campaignsQuery.error}
      isLoading={campaignsQuery.isLoading}
      title={moduleMeta?.title ?? 'Медосмотры'}
    >
    <div className="flex flex-col gap-6">
      <ModulePageHeader
        title={`${moduleMeta?.code ?? 'M08'} — ${moduleMeta?.title ?? 'Медосмотры'}`}
        description="Кампании осмотров: черновик, активация, закрытие и предпросмотр списка."
      />
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Новая кампания</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex flex-1 flex-col gap-1">
            <Label htmlFor="camp-title">Название</Label>
            <Input id="camp-title" value={title} onChange={(e) => setTitle(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1 sm:w-32">
            <Label htmlFor="camp-year">Год кампании</Label>
            <Input id="camp-year" type="number" value={year} onChange={(e) => setYear(e.target.value)} />
          </div>
          <Button
            type="button"
            disabled={!title.trim() || createMutation.isPending}
            onClick={() => createMutation.mutate()}
          >
            Создать
          </Button>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Кампании медосмотров</CardTitle>
          <CardDescription>{campaignsQuery.data?.length ?? 0} кампаний в реестре</CardDescription>
        </CardHeader>
        <CardContent>
          <QueryState
            isLoading={campaignsQuery.isLoading}
            error={campaignsQuery.error}
            isEmpty={(campaignsQuery.data?.length ?? 0) === 0}
            emptyTitle="Кампаний пока нет"
            emptyDescription="Укажите название и год, затем создайте кампанию медосмотра."
          >
            <div className="flex flex-col gap-3">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Кампания</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead>Год</TableHead>
                  <TableHead className="text-right">Действия</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {campaignsQuery.data?.map((c, index) => (
                  <MotionTableRow key={c.id} index={index}>
                    <TableCell>{c.title}</TableCell>
                    <TableCell>
                      <Badge variant="outline">
                        {WORKFLOW_LABELS[c.workflow_status] ?? statusLabel(c.workflow_status)}
                      </Badge>
                    </TableCell>
                    <TableCell>{c.campaign_year ?? '—'}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex flex-wrap justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() =>
                            patchYearMutation.mutate({
                              id: c.id,
                              campaign_year: Number(year) || new Date().getFullYear(),
                            })
                          }
                        >
                          Сохранить год
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={c.workflow_status !== 'draft'}
                          onClick={() => activateMutation.mutate(c.id)}
                        >
                          Активировать
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={c.workflow_status !== 'active'}
                          onClick={() => closeMutation.mutate(c.id)}
                        >
                          Закрыть
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          onClick={() => setPreviewCampaignId(c.id)}
                        >
                          Список
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={wordMutation.isPending}
                          onClick={() => wordMutation.mutate(c.id)}
                        >
                          Скачать документ
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={excelMutation.isPending}
                          onClick={() => excelMutation.mutate(c.id)}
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
            </div>
          </QueryState>
        </CardContent>
      </Card>
      {previewCampaignId ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Подбор работников (предпросмотр)</CardTitle>
          </CardHeader>
          <CardContent>
            <QueryState
              isLoading={eligibleQuery.isLoading}
              error={eligibleQuery.error}
              isEmpty={(eligibleQuery.data?.preview?.length ?? 0) === 0}
              emptyTitle="В предпросмотре никого нет"
              emptyDescription="Проверьте, что в реестре работников есть люди с должностью, и что кампания ещё не закрыта."
            >
              {eligibleQuery.data ? (
                <div className="flex flex-col gap-2 text-sm">
                  <p>
                    Всего в организации: {eligibleQuery.data.total_employees ?? 0}, в предпросмотре:{' '}
                    {(eligibleQuery.data.preview ?? []).length}
                  </p>
                  <ul className="list-disc pl-5">
                    {(eligibleQuery.data.preview ?? []).map((row) => (
                      <li key={row.employee_id}>
                        {row.full_name} — {row.position_title || 'без должности'}
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null}
            </QueryState>
          </CardContent>
        </Card>
      ) : null}
    </div>
    </ModuleAccessGate>
  )
}