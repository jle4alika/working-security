import type { ModuleCode } from '@/shared/config/modules'
import { modulePathSegment } from '@/shared/config/module-routes'

/**
 * Пути URL. Лежат в shared, чтобы pages/widgets/features не импортировали слой app.
 * Контракт кабинета: org id в path, см. docs/backend/handoff-frontend.md.
 */
export const ROUTES = {
  home: '/',
  billing: '/billing',
  feature: (code: string) => `/features/${code}`,
  authLogin: '/auth/login',
  authRegister: '/auth/register',
  authForgotPassword: '/auth/forgot-password',
  cabinetStart: '/cabinet/start',
  cabinet: (orgId: string) => `/cabinet/${orgId}`,
  cabinetBilling: (orgId: string) => `/cabinet/${orgId}/billing`,
  cabinetModule: (orgId: string, code: ModuleCode) =>
    `/cabinet/${orgId}/${modulePathSegment(code)}`,
  cabinetM01Detail: (orgId: string, auditId: string) => `/cabinet/${orgId}/m01/${auditId}`,
  cabinetM02Detail: (orgId: string, id: string) => `/cabinet/${orgId}/m02/${id}`,
  cabinetM03Detail: (orgId: string, id: string) => `/cabinet/${orgId}/m03/${id}`,
  cabinetM04Detail: (orgId: string, id: string) => `/cabinet/${orgId}/m04/${id}`,
  admin: '/admin',
  adminLeads: '/admin/leads',
  adminAuditLog: '/admin/audit-log',
  adminChecklist: '/admin/checklist',
  adminReferenceEditions: '/admin/reference-editions',
  adminReferenceImports: '/admin/reference-imports',
  adminSfrActivities: '/admin/sfr-activities',
  adminRiskLevels: '/admin/risk-levels',
  profilePrivacy: '/profile',
  cabinetProfile: (orgId: string) => `/cabinet/${orgId}/profile`,
  legal: '/legal',
  documentForms: '/catalog/forms',
  publicAudit: (token: string) => `/p/audit/${token}`,
  publicCockpit: (token: string) => `/p/cockpit/${token}`,
  publicExam: (token: string) => `/p/exam/${token}`,
  publicCourse: (token: string) => `/p/course/${token}`,
  publicEquipment: (token: string) => `/p/equipment/${token}`,
} as const

/** Заглушки модулей M01–M21 для волн 3–7 (менять только соответствующую страницу). */
export const CABINET_MODULE_STUB_ROUTES = [
  'm01',
  'm02',
  'm03',
  'm04',
  'm05',
  'm06',
  'm07',
  'm08',
  'm09',
  'm10',
  'm11',
  'm12',
  'm13',
  'm14',
  'm15',
  'm16',
  'm17',
  'm18',
  'm19',
  'm20',
  'm21',
] as const
