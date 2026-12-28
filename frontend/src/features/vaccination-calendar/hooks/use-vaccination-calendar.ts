import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchEmployees } from '@/entities/employee'
import {
  bulkVaccination,
  createVaccinationEvent,
  downloadVaccinationEventExcel,
  downloadVaccinationEventWord,
  fetchEmployeeVaccinationCard,
  fetchVaccinationCalendar,
  fetchVaccinationEvents,
  fetchVaccinationOverdue,
  patchVaccinationEvent,
  type BulkVaccinationEntry,
} from '@/entities/vaccination'
import { readableError } from '@/shared/lib/ru-labels'

const m09Keys = {
  calendar: (orgId: string, year: number) => ['m09', orgId, 'calendar', year] as const,
  events: (orgId: string) => ['m09', orgId, 'events'] as const,
  overdue: (orgId: string) => ['m09', orgId, 'overdue'] as const,
  card: (orgId: string, employeeId: string) => ['m09', orgId, 'card', employeeId] as const,
}

type UseVaccinationCalendarArgs = {
  orgId: string
  year: number
  visitTitle: string
  bulkEmployeeIds: string[]
  bulkVaccine: string
  bulkDate: string
  setBulkOpen: (open: boolean) => void
  onBulkCreated?: () => void
  cardEmployeeId: string
  singleTitle: string
  singleEmployeeId: string
  singleVaccine: string
  singleDate: string
  onSingleCreated: () => void
}

export function useVaccinationCalendar({
  orgId,
  year,
  visitTitle,
  bulkEmployeeIds,
  bulkVaccine,
  bulkDate,
  setBulkOpen,
  onBulkCreated,
  cardEmployeeId,
  singleTitle,
  singleEmployeeId,
  singleVaccine,
  singleDate,
  onSingleCreated,
}: UseVaccinationCalendarArgs) {
  const queryClient = useQueryClient()

  const calendarQuery = useQuery({
    queryKey: m09Keys.calendar(orgId, year),
    queryFn: () => fetchVaccinationCalendar(orgId, year),
  })

  const eventsQuery = useQuery({
    queryKey: m09Keys.events(orgId),
    queryFn: () => fetchVaccinationEvents(orgId),
  })

  const overdueQuery = useQuery({
    queryKey: m09Keys.overdue(orgId),
    queryFn: () => fetchVaccinationOverdue(orgId),
  })

  const employeesQuery = useQuery({
    queryKey: ['employees', orgId],
    queryFn: () => fetchEmployees(orgId),
  })

  const cardQuery = useQuery({
    queryKey: m09Keys.card(orgId, cardEmployeeId),
    queryFn: () => fetchEmployeeVaccinationCard(orgId, cardEmployeeId),
    enabled: Boolean(orgId && cardEmployeeId),
  })

  const refreshLists = () => {
    void queryClient.invalidateQueries({ queryKey: m09Keys.calendar(orgId, year) })
    void queryClient.invalidateQueries({ queryKey: m09Keys.events(orgId) })
    void queryClient.invalidateQueries({ queryKey: m09Keys.overdue(orgId) })
    if (cardEmployeeId) {
      void queryClient.invalidateQueries({ queryKey: m09Keys.card(orgId, cardEmployeeId) })
    }
  }

  const patchStatus = useMutation({
    mutationFn: ({ eventId, recordStatus }: { eventId: string; recordStatus: string }) =>
      patchVaccinationEvent(orgId, eventId, { record_status: recordStatus }),
    onSuccess: () => {
      toast.success('Статус прививки сохранён')
      refreshLists()
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const createMutation = useMutation({
    mutationFn: () =>
      createVaccinationEvent(orgId, {
        title: singleTitle.trim() || `Прививка: ${singleVaccine.trim()}`,
        payload: {
          employee_id: singleEmployeeId,
          vaccine_code: singleVaccine.trim(),
          event_date: singleDate,
          record_status: 'done',
          schedule_year: year,
        },
      }),
    onSuccess: () => {
      toast.success('Запись прививки добавлена')
      onSingleCreated()
      refreshLists()
    },
    onError: (e: Error) => toast.error(readableError(e, 'Не удалось сохранить прививку.')),
  })

  const bulkMutation = useMutation({
    mutationFn: (entries: BulkVaccinationEntry[]) =>
      bulkVaccination(orgId, {
        visit_title: visitTitle.trim() || 'Массовая вакцинация',
        schedule_year: year,
        entries,
      }),
    onSuccess: (res) => {
      toast.success(`Записано событий: ${res.created_count}`)
      onBulkCreated?.()
      setBulkOpen(false)
      refreshLists()
    },
    onError: (e: Error) =>
      toast.error(readableError(e, 'Не удалось записать прививки после визита.')),
  })

  const wordMutation = useMutation({
    mutationFn: (eventId: string) => downloadVaccinationEventWord(orgId, eventId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (eventId: string) => downloadVaccinationEventExcel(orgId, eventId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  const submitSingle = () => {
    if (!singleEmployeeId || !singleVaccine.trim()) {
      toast.error('Укажите работника и вакцину')
      return
    }
    createMutation.mutate()
  }

  const submitBulk = () => {
    if (bulkEmployeeIds.length === 0 || !bulkVaccine.trim()) {
      toast.error('Выберите хотя бы одного работника и укажите вакцину')
      return
    }
    const vaccine = bulkVaccine.trim()
    bulkMutation.mutate(
      bulkEmployeeIds.map((employee_id) => ({
        employee_id,
        vaccine_code: vaccine,
        event_date: bulkDate,
        record_status: 'done',
      })),
    )
  }

  return {
    calendarQuery,
    eventsQuery,
    overdueQuery,
    employeesQuery,
    cardQuery,
    bulkMutation,
    createMutation,
    patchStatus,
    submitSingle,
    submitBulk,
    wordMutation,
    excelMutation,
  }
}
