import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { createDepartment, fetchDepartments, patchDepartment } from '@/entities/department'
import {
  createEmployee,
  createOrgImport,
  fetchEmployees,
  fetchOrgImportJob,
  fetchTrainingEligibility,
  patchEmployee,
  type OrgImportType,
} from '@/entities/employee'
import { ApiError } from '@/shared/api/client'
import { requestAndDownloadDocument } from '@/shared/api/document-export-api'
import { orgApiPath } from '@/shared/lib/org-api-path'
import { readFileAsBase64 } from '@/shared/lib/read-file-b64'

import { m05QueryKeys } from '../model/query-keys'

type UseEmployeeRegistryArgs = {
  orgId: string
  includeArchived: boolean
  eligibilityDate: string
  setEligibilityEmpId: (id: string | null) => void
  setEligibilityResult: (value: string | null) => void
  setEligibilityError: (value: string | null) => void
  importType: OrgImportType
  importTitle: string
  importFile: File | null
  importJobId: string | null
  setImportJobId: (id: string | null) => void
  setImportActionError: (value: string | null) => void
  newEmpName: string
  newEmpPosition: string
  newEmpDepartmentId: string
  setNewEmpName: (value: string) => void
  setNewEmpPosition: (value: string) => void
  setNewEmpDepartmentId: (value: string) => void
  newDeptName: string
  setNewDeptName: (value: string) => void
  setEditDeptId: (id: string | null) => void
}

export function useEmployeeRegistry({
  orgId,
  includeArchived,
  eligibilityDate,
  setEligibilityEmpId,
  setEligibilityResult,
  setEligibilityError,
  importType,
  importTitle,
  importFile,
  importJobId,
  setImportJobId,
  setImportActionError,
  newEmpName,
  newEmpPosition,
  newEmpDepartmentId,
  setNewEmpName,
  setNewEmpPosition,
  setNewEmpDepartmentId,
  newDeptName,
  setNewDeptName,
  setEditDeptId,
}: UseEmployeeRegistryArgs) {
  const queryClient = useQueryClient()

  const employeesQuery = useQuery({
    queryKey: m05QueryKeys.employees(orgId, includeArchived),
    queryFn: () => fetchEmployees(orgId, includeArchived),
  })

  const departmentsQuery = useQuery({
    queryKey: m05QueryKeys.departments(orgId),
    queryFn: () => fetchDepartments(orgId),
  })

  const createEmpMutation = useMutation({
    mutationFn: () =>
      createEmployee(orgId, {
        full_name: newEmpName.trim(),
        position_title: newEmpPosition.trim(),
        ...(newEmpDepartmentId ? { department_id: newEmpDepartmentId } : {}),
      }),
    onSuccess: (emp) => {
      toast.success(
        emp.duplicate_warning
          ? 'Работник добавлен (возможен дубликат ФИО)'
          : 'Работник добавлен',
      )
      setNewEmpName('')
      setNewEmpPosition('')
      setNewEmpDepartmentId('')
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.employees(orgId, includeArchived) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const createDeptMutation = useMutation({
    mutationFn: () => createDepartment(orgId, { name: newDeptName.trim() }),
    onSuccess: () => {
      toast.success('Подразделение создано')
      setNewDeptName('')
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.departments(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const patchDeptMutation = useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) =>
      patchDepartment(orgId, id, { name }),
    onSuccess: () => {
      toast.success('Подразделение обновлено')
      setEditDeptId(null)
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.departments(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const assignDepartmentMutation = useMutation({
    mutationFn: ({ id, departmentId }: { id: string; departmentId: string }) =>
      patchEmployee(orgId, id, { department_id: departmentId }),
    onSuccess: () => {
      toast.success('Подразделение работника сохранено')
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.employees(orgId, includeArchived) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const archiveMutation = useMutation({
    mutationFn: ({ id, archived }: { id: string; archived: boolean }) =>
      patchEmployee(orgId, id, { archived }),
    onSuccess: () => {
      toast.success('Статус работника обновлён')
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.employees(orgId, includeArchived) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const importJobQuery = useQuery({
    queryKey: m05QueryKeys.importJob(orgId, importJobId ?? ''),
    queryFn: () => fetchOrgImportJob(orgId, importJobId!),
    enabled: Boolean(importJobId),
    refetchInterval: (query) => {
      const status = query.state.data?.status
      if (status && status !== 'pending' && status !== 'processing') return false
      return 2000
    },
  })

  const checkEligibility = async (employeeId: string) => {
    setEligibilityEmpId(employeeId)
    setEligibilityResult(null)
    setEligibilityError(null)
    try {
      const res = await fetchTrainingEligibility(orgId, employeeId, eligibilityDate)
      setEligibilityResult(
        res.allowed
          ? `Обучение допустимо на ${res.on_date}`
          : `Обучение недоступно (${res.reason ?? 'причина не указана'})`,
      )
    } catch (e) {
      setEligibilityError(e instanceof Error ? e.message : 'Ошибка проверки')
    }
  }

  const journalMutation = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, 'employees/documents/training-journal/excel'),
        'zhurnal-instruktazhej.xlsx',
      ),
    onSuccess: () => toast.success('Журнал инструктажей скачан'),
    onError: (e: Error) => toast.error(e.message),
  })

  const runImport = async () => {
    setImportActionError(null)
    if (!importTitle.trim()) {
      setImportActionError('Укажите название задачи импорта')
      return
    }
    if (!importFile) {
      setImportActionError('Выберите файл — без него импорт не примется.')
      return
    }
    try {
      const file_b64 = await readFileAsBase64(importFile)
      const job = await createOrgImport(orgId, importType, {
        title: importTitle.trim(),
        file_b64,
      })
      setImportJobId(job.job_id)
      const created = job.payload?.created_count
      const warnings = job.payload?.duplicate_warnings
      const hasDuplicate = Array.isArray(warnings) && warnings.length > 0
      toast.success(
        hasDuplicate
          ? 'Работники добавлены в реестр (возможен дубликат ФИО)'
          : typeof created === 'number' && created > 0
            ? 'Работники из файла добавлены в реестр'
            : 'Импорт поставлен в очередь',
      )
      void queryClient.invalidateQueries({
        queryKey: m05QueryKeys.employees(orgId, includeArchived),
      })
      void queryClient.invalidateQueries({ queryKey: m05QueryKeys.departments(orgId) })
    } catch (e) {
      const msg = e instanceof ApiError ? e.message : e instanceof Error ? e.message : 'Ошибка'
      setImportActionError(msg)
    }
  }

  return {
    employeesQuery,
    departmentsQuery,
    createEmpMutation,
    createDeptMutation,
    patchDeptMutation,
    assignDepartmentMutation,
    archiveMutation,
    importJobQuery,
    journalMutation,
    checkEligibility,
    runImport,
  }
}
