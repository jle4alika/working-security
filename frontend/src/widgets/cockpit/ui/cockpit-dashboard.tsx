import { useCockpitDashboard, ManagerSummaryExport } from '@/features/cockpit'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { ModuleRequestState, moduleForbidden } from '@/shared/ui/module-request-state'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'

import { CockpitFeedPage } from './cockpit-feed'
import { CockpitOverviewPage } from './cockpit-overview'
import { ExpenseForecastChart } from './expense-forecast'
import { OrganizationRadarView } from './organization-radar'
import { TaskQueuePage } from './task-queue'

type CockpitModulePageProps = {
  orgId: string
}

export function CockpitModulePage({ orgId }: CockpitModulePageProps) {
  const { summaryQuery, radarQuery, feedQuery } = useCockpitDashboard(orgId)

  const forbidden =
    moduleForbidden(summaryQuery.error) ||
    moduleForbidden(radarQuery.error) ||
    moduleForbidden(feedQuery.error)

  const tasks = summaryQuery.data?.tasks ?? []

  const gateError = summaryQuery.error ?? radarQuery.error ?? feedQuery.error
  const gateLoading =
    summaryQuery.isLoading || radarQuery.isLoading || feedQuery.isLoading

  return (
    <ModuleAccessGate orgId={orgId} error={gateError} isLoading={gateLoading} title="Пульт специалиста">
      <ModuleRequestState isLoading={gateLoading} error={forbidden ? null : gateError}>
        <Tabs defaultValue="overview">
          <TabsList className="flex flex-wrap h-auto">
            <TabsTrigger value="overview">Сводка</TabsTrigger>
            <TabsTrigger value="tasks">Дела</TabsTrigger>
            <TabsTrigger value="radar">Радар</TabsTrigger>
            <TabsTrigger value="feed">Лента</TabsTrigger>
            <TabsTrigger value="export">Отчёт</TabsTrigger>
          </TabsList>
          <TabsContent value="overview" className="mt-4">
            {summaryQuery.data ? <CockpitOverviewPage summary={summaryQuery.data} /> : null}
          </TabsContent>
          <TabsContent value="tasks" className="mt-4">
            <TaskQueuePage orgId={orgId} tasks={tasks} />
          </TabsContent>
          <TabsContent value="radar" className="mt-4 flex flex-col gap-4">
            {radarQuery.data ? <OrganizationRadarView radar={radarQuery.data} /> : null}
            {radarQuery.data ? (
              <ExpenseForecastChart expenseForecast={radarQuery.data.expense_forecast} />
            ) : null}
          </TabsContent>
          <TabsContent value="feed" className="mt-4">
            {feedQuery.data ? <CockpitFeedPage feed={feedQuery.data} /> : null}
          </TabsContent>
          <TabsContent value="export" className="mt-4">
            <ManagerSummaryExport orgId={orgId} />
          </TabsContent>
        </Tabs>
      </ModuleRequestState>
    </ModuleAccessGate>
  )
}
