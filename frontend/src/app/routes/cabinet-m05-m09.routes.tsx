import { Route } from 'react-router-dom'

import { EmployeeRegistryPage } from '@/pages/cabinet/m05/employee-registry-page'
import { ProgramListPage } from '@/pages/cabinet/m06/program-list-page'
import { TimesheetCalendarPage } from '@/pages/cabinet/m07/timesheet-calendar-page'
import { CampaignListPage } from '@/pages/cabinet/m08/campaign-list-page'
import { VaccinationDashboardPage } from '@/pages/cabinet/m09/vaccination-dashboard-page'

/** Маршруты модулей M05–M09 (волна 4). Подключаются внутри CabinetShell. */
export const cabinetM05M09Routes = (
  <>
    <Route path="m05/*" element={<EmployeeRegistryPage />} />
    <Route path="m06/*" element={<ProgramListPage />} />
    <Route path="m07/*" element={<TimesheetCalendarPage />} />
    <Route path="m08/*" element={<CampaignListPage />} />
    <Route path="m09/*" element={<VaccinationDashboardPage />} />
  </>
)