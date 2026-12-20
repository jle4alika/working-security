import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  approveCurriculum,
  createCurriculum,
  createInternship,
  downloadCurriculumProgramExcel,
  downloadCurriculumProgramWord,
  downloadInternshipExcel,
  downloadInternshipWord,
  fetchCurricula,
  fetchInternships,
  fetchShiftReadiness,
  patchCurriculum,
} from '@/entities/curriculum'
import { fetchEmployees } from '@/entities/employee'
import { readableError } from '@/shared/lib/ru-labels'

const m06Keys = {
  curricula: (orgId: string) => ['m06', orgId, 'curricula'] as const,
  internships: (orgId: string) => ['m06', orgId, 'internships'] as const,
}

type UseTrainingProgramsArgs = {
  orgId: string
  progTitle: string
  progType: string
  progHours: string
  progPractice: string
  setProgTitle: (value: string) => void
  intTitle: string
  intEmployeeId: string
  intProgramId: string
  setIntTitle: (value: string) => void
  fromDate: string
  toDate: string
  setReadinessOrderId: (id: string | null) => void
  setReadinessText: (value: string | null) => void
}

export function useTrainingPrograms({
  orgId,
  progTitle,
  progType,
  progHours,
  progPractice,
  setProgTitle,
  intTitle,
  intEmployeeId,
  intProgramId,
  setIntTitle,
  fromDate,
  toDate,
  setReadinessOrderId,
  setReadinessText,
}: UseTrainingProgramsArgs) {
  const queryClient = useQueryClient()

  const curriculaQuery = useQuery({
    queryKey: m06Keys.curricula(orgId),
    queryFn: () => fetchCurricula(orgId),
  })

  const internshipsQuery = useQuery({
    queryKey: m06Keys.internships(orgId),
    queryFn: () => fetchInternships(orgId),
  })

  const employeesQuery = useQuery({
    queryKey: ['employees', orgId],
    queryFn: () => fetchEmployees(orgId),
  })

  const createProgMutation = useMutation({
    mutationFn: () =>
      createCurriculum(orgId, {
        title: progTitle.trim(),
        payload: {
          program_type: progType,
          total_hours: Number(progHours) || 0,
          practice_percent: Number(progPractice) || 0,
        },
      }),
    onSuccess: () => {
      toast.success('Программа создана')
      setProgTitle('')
      void queryClient.invalidateQueries({ queryKey: m06Keys.curricula(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const approveMutation = useMutation({
    mutationFn: (programId: string) => approveCurriculum(orgId, programId),
    onSuccess: () => {
      toast.success('Программа утверждена')
      void queryClient.invalidateQueries({ queryKey: m06Keys.curricula(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const patchProgMutation = useMutation({
    mutationFn: ({
      id,
      total_hours,
      practice_percent,
    }: {
      id: string
      total_hours: number
      practice_percent: number
    }) => patchCurriculum(orgId, id, { total_hours, practice_percent }),
    onSuccess: () => {
      toast.success('Параметры программы сохранены')
      void queryClient.invalidateQueries({ queryKey: m06Keys.curricula(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const createIntMutation = useMutation({
    mutationFn: () =>
      createInternship(orgId, {
        title: intTitle.trim(),
        employee_id: intEmployeeId,
        program_id: intProgramId || null,
      }),
    onSuccess: () => {
      toast.success('Стажировка создана')
      setIntTitle('')
      void queryClient.invalidateQueries({ queryKey: m06Keys.internships(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const programWordMutation = useMutation({
    mutationFn: (programId: string) => downloadCurriculumProgramWord(orgId, programId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const programExcelMutation = useMutation({
    mutationFn: (programId: string) => downloadCurriculumProgramExcel(orgId, programId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const internshipWordMutation = useMutation({
    mutationFn: (orderId: string) => downloadInternshipWord(orgId, orderId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const internshipExcelMutation = useMutation({
    mutationFn: (orderId: string) => downloadInternshipExcel(orgId, orderId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const checkReadiness = async (orderId: string) => {
    setReadinessOrderId(orderId)
    try {
      const res = await fetchShiftReadiness(orgId, orderId, fromDate, toDate)
      setReadinessText(
        res.ready
          ? `Готово: ${res.counted_shifts}/${res.required_shifts} смен`
          : `Недостаточно смен: ${res.counted_shifts}/${res.required_shifts}`,
      )
    } catch (e) {
      setReadinessText(e instanceof Error ? e.message : 'Ошибка')
    }
  }

  return {
    curriculaQuery,
    internshipsQuery,
    employeesQuery,
    createProgMutation,
    approveMutation,
    patchProgMutation,
    createIntMutation,
    programWordMutation,
    programExcelMutation,
    internshipWordMutation,
    internshipExcelMutation,
    checkReadiness,
  }
}
