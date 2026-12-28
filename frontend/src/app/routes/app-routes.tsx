import { Navigate, Route, Routes } from 'react-router-dom'

import { RequireAuth } from '@/app/routes/require-auth'
import { adminRouteElements } from '@/app/routes/admin-routes'
import { ForgotPasswordPage } from '@/pages/auth/forgot-password-page'
import { LoginPage } from '@/pages/auth/login-page'
import { RegisterPage } from '@/pages/auth/register-page'
import { CabinetBillingPage } from '@/pages/cabinet/cabinet-billing-page'
import { CabinetHomePage } from '@/pages/cabinet/cabinet-home-page'
import { AuditDetailPage } from '@/pages/cabinet/m01/audit-detail-page'
import { AuditListPage } from '@/pages/cabinet/m01/audit-list-page'
import { PrescriptionDetailPage } from '@/pages/cabinet/m02/prescription-detail-page'
import { PrescriptionListPage } from '@/pages/cabinet/m02/prescription-list-page'
import { InstructionDetailPage } from '@/pages/cabinet/m03/instruction-detail-page'
import { InstructionListPage } from '@/pages/cabinet/m03/instruction-list-page'
import { DocumentPackDetailPage } from '@/pages/cabinet/m04/document-pack-detail-page'
import { DocumentPackListPage } from '@/pages/cabinet/m04/document-pack-list-page'
import { M10RisksPage } from '@/pages/cabinet/m10-risks-page'
import { M11SoutPage } from '@/pages/cabinet/m11-sout-page'
import { M12PpePage } from '@/pages/cabinet/m12-ppe-page'
import { M13IncidentsPage } from '@/pages/cabinet/m13-incidents-page'
import { M14WorkPermitsPage } from '@/pages/cabinet/m14-work-permits-page'
import { M15CockpitPage } from '@/pages/cabinet/m15-cockpit-page'
import { M16OtPlanPage } from '@/pages/cabinet/m16-ot-plan-page'
import { M17SfrPage } from '@/pages/cabinet/m17-sfr-page'
import { ModuleStubPage } from '@/pages/cabinet/module-stub-page'
import { OnboardingPage } from '@/pages/cabinet/onboarding-page'
import { BillingPage } from '@/pages/public/billing-page'
import { FeaturePage } from '@/pages/public/feature-page'
import { HomePage } from '@/pages/public/home-page'
import { DocumentFormsPage } from '@/pages/public/document-forms-page'
import { LegalDocumentsPage } from '@/pages/public/legal-documents-page'
import { PublicAuditPage } from '@/pages/public/public-audit-page'
import { PublicCockpitPage } from '@/pages/public/public-cockpit-page'
import { PublicCoursePage } from '@/pages/public-token/public-course-page'
import { PublicEquipmentPage } from '@/pages/public-token/public-equipment-page'
import { PublicExamPage } from '@/pages/public-token/public-exam-page'
import { ProfilePrivacyPage } from '@/pages/profile/profile-privacy-page'
import { cabinetM05M09Routes } from '@/app/routes/cabinet-m05-m09.routes'
import { cabinetModuleSlugRoutes } from '@/app/routes/cabinet-module-slug-routes'
import { CabinetShell } from '@/widgets/cabinet-shell/ui/cabinet-shell'
import { PublicLayout } from '@/widgets/public-layout/ui/public-layout'

/**
 * Маршруты приложения. Следующие волны: добавляйте Route здесь или
 * подключайте отдельные массивы маршрутов — не перезаписывайте app/App.tsx целиком.
 */
export function AppRoutes() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/billing" element={<BillingPage />} />
        <Route path="/features/:code" element={<FeaturePage />} />
      </Route>
      <Route path="/auth/login" element={<LoginPage />} />
      <Route path="/auth/register" element={<RegisterPage />} />
      <Route path="/auth/forgot-password" element={<ForgotPasswordPage />} />
      <Route element={<RequireAuth />}>
        <Route path="/cabinet/start" element={<OnboardingPage />} />
        <Route path="/cabinet/:orgId" element={<CabinetShell />}>
          <Route index element={<CabinetHomePage />} />
          <Route path="billing" element={<CabinetBillingPage />} />
          <Route path="profile" element={<ProfilePrivacyPage />} />
          <Route path="m01">
            <Route index element={<AuditListPage />} />
            <Route path=":auditId" element={<AuditDetailPage />} />
          </Route>
          <Route path="m02">
            <Route index element={<PrescriptionListPage />} />
            <Route path=":roundId" element={<PrescriptionDetailPage />} />
          </Route>
          <Route path="m03">
            <Route index element={<InstructionListPage />} />
            <Route path=":projectId" element={<InstructionDetailPage />} />
          </Route>
          <Route path="m04">
            <Route index element={<DocumentPackListPage />} />
            <Route path=":runId" element={<DocumentPackDetailPage />} />
          </Route>
          {cabinetM05M09Routes}
          {cabinetModuleSlugRoutes}
          <Route path="m10" element={<M10RisksPage />} />
          <Route path="m11" element={<M11SoutPage />} />
          <Route path="m12" element={<M12PpePage />} />
          <Route path="m13" element={<M13IncidentsPage />} />
          <Route path="m14" element={<M14WorkPermitsPage />} />
          <Route path="m15" element={<M15CockpitPage />} />
          <Route path="m16" element={<M16OtPlanPage />} />
          <Route path="m17" element={<M17SfrPage />} />
          <Route path=":moduleSegment" element={<ModuleStubPage />} />
        </Route>
        <Route path="/profile" element={<ProfilePrivacyPage />} />
        {adminRouteElements}
      </Route>
      <Route element={<PublicLayout />}>
        <Route path="/legal" element={<LegalDocumentsPage />} />
        <Route path="/catalog/forms" element={<DocumentFormsPage />} />
        <Route path="/forms" element={<Navigate to="/catalog/forms" replace />} />
        <Route path="/document-forms" element={<Navigate to="/catalog/forms" replace />} />
      </Route>
      <Route path="/p/audit/:token" element={<PublicAuditPage />} />
      <Route path="/p/cockpit/:token" element={<PublicCockpitPage />} />
      <Route path="/p/exam/:token" element={<PublicExamPage />} />
      <Route path="/p/course/:token" element={<PublicCoursePage />} />
      <Route path="/p/equipment/:token" element={<PublicEquipmentPage />} />
    </Routes>
  )
}