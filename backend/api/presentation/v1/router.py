from fastapi import APIRouter

from presentation.v1.admin.reference_imports import router as admin_reference_imports_router
from presentation.v1.admin.routers import router as admin_router
from presentation.v1.audit.routers import router as audit_router
from presentation.v1.billing.routers import router as billing_router
from presentation.v1.cockpit.routers import public_router as cockpit_public_router
from presentation.v1.cockpit.routers import router as cockpit_router
from presentation.v1.employees.routers import router as employees_router
from presentation.v1.imports.routers import router as imports_router
from presentation.v1.instructions.routers import router as instructions_router
from presentation.v1.curricula.routers import router as curricula_router
from presentation.v1.timesheet.routers import router as timesheet_router
from presentation.v1.medical.routers import router as medical_router
from presentation.v1.vaccination.routers import router as vaccination_router
from presentation.v1.risk_assessment.routers import router as risk_assessment_router
from presentation.v1.sout.routers import router as sout_router
from presentation.v1.ppe.routers import router as ppe_router
from presentation.v1.incidents.routers import router as incidents_router
from presentation.v1.work_permits.routers import router as work_permits_router
from presentation.v1.ot_plan.routers import router as ot_plan_router
from presentation.v1.sfr.routers import router as sfr_router
from presentation.v1.prescriptions.routers import router as prescriptions_router
from presentation.v1.chatbot_courses.routers import router as chatbot_courses_router
from presentation.v1.document_pack.routers import router as document_pack_router
from presentation.v1.equipment.routers import router as equipment_router
from presentation.v1.exams.routers import router as exams_router
from presentation.v1.plant3d.routers import router as plant3d_router
from presentation.v1.files.routers import router as files_router
from presentation.v1.jobs.routers import router as jobs_router
from presentation.v1.leads.routers import router as leads_router
from presentation.v1.organizations.routers import router as organizations_router
from presentation.v1.privacy.routers import router as privacy_router
from presentation.v1.public.routers import router as public_router
from presentation.v1.users.routers import router as users_profile_router

try:
    from presentation.v1.modules.generated_routers import router as modules_router
except ImportError:
    modules_router = APIRouter()

api_v1_router = APIRouter()
api_v1_router.include_router(users_profile_router)
api_v1_router.include_router(public_router)
api_v1_router.include_router(organizations_router)
api_v1_router.include_router(billing_router)
api_v1_router.include_router(leads_router)
api_v1_router.include_router(privacy_router)
api_v1_router.include_router(admin_router)
api_v1_router.include_router(admin_reference_imports_router)
api_v1_router.include_router(cockpit_router)
api_v1_router.include_router(cockpit_public_router)
api_v1_router.include_router(employees_router)
api_v1_router.include_router(imports_router)
api_v1_router.include_router(audit_router)
api_v1_router.include_router(prescriptions_router)
api_v1_router.include_router(instructions_router)
api_v1_router.include_router(curricula_router)
api_v1_router.include_router(timesheet_router)
api_v1_router.include_router(medical_router)
api_v1_router.include_router(vaccination_router)
api_v1_router.include_router(risk_assessment_router)
api_v1_router.include_router(sout_router)
api_v1_router.include_router(ppe_router)
api_v1_router.include_router(incidents_router)
api_v1_router.include_router(work_permits_router)
api_v1_router.include_router(ot_plan_router)
api_v1_router.include_router(sfr_router)
api_v1_router.include_router(files_router)
api_v1_router.include_router(jobs_router)
api_v1_router.include_router(document_pack_router)
api_v1_router.include_router(plant3d_router)
api_v1_router.include_router(exams_router)
api_v1_router.include_router(chatbot_courses_router)
api_v1_router.include_router(equipment_router)
api_v1_router.include_router(modules_router)  # после уточняющих plant3d/* путей
