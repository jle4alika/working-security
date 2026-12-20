import { Route } from 'react-router-dom'

import { AdminAuditLogPage } from '@/pages/admin/admin-audit-log-page'
import { AdminChecklistPage } from '@/pages/admin/admin-checklist-page'
import { AdminHomePage } from '@/pages/admin/admin-home-page'
import { AdminLayout } from '@/pages/admin/admin-layout'
import { AdminLeadsPage } from '@/pages/admin/admin-leads-page'
import { AdminReferenceEditionsPage } from '@/pages/admin/admin-reference-editions-page'
import { AdminReferenceImportsPage } from '@/pages/admin/admin-reference-imports-page'
import { AdminRiskLevelsPage } from '@/pages/admin/admin-risk-levels-page'
import { AdminSfrActivitiesPage } from '@/pages/admin/admin-sfr-activities-page'

export const adminRouteElements = (
  <Route path="/admin" element={<AdminLayout />}>
    <Route index element={<AdminHomePage />} />
    <Route path="leads" element={<AdminLeadsPage />} />
    <Route path="audit-log" element={<AdminAuditLogPage />} />
    <Route path="checklist" element={<AdminChecklistPage />} />
    <Route path="reference-editions" element={<AdminReferenceEditionsPage />} />
    <Route path="reference-imports" element={<AdminReferenceImportsPage />} />
    <Route path="sfr-activities" element={<AdminSfrActivitiesPage />} />
    <Route path="risk-levels" element={<AdminRiskLevelsPage />} />
  </Route>
)