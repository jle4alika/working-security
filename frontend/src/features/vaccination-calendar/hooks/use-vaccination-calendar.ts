import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchEmployees } from '@/entities/employee'
import {
  bulkVaccination,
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
  bulkEmployeeId: string
  bulkVaccine: string
  bulkDate: string
  setBulkOpen: (open: boolean) => void
  cardEmployeeId: string
}

export function useVaccinationCalendar({
  orgId,
  year,
  visitTitle,
  bulkEmployeeId,
  bulkVaccine,
  bulkDate,
  setBulkOpen,
  cardEmployeeId,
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

  const bulkMutation = useMutation({
    mutationFn: (entries: BulkVaccinationEntry[]) =>
      bulkVaccination(orgId, {
        visit_title: visitTitle.trim() || 'Массовая вакцинация',
        schedule_year: year,
        entries,
      }),
    onSuccess: (res) => {
      toast.success(`Записано событий: ${res.created_count}`)
      setBulkOpen(false)
      refreshLists()
    },
    onError: (e: Error) => toast.error(e.message),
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

  const submitBulk = () => {
    if (!bulkEmployeeId || !bulkVaccine.trim()) {
      toast.error('Укажите работника и вакцину')
      return
    }
    bulkMutation.mutate([
      {
        employee_id: bulkEmployeeId,
        vaccine_code: bulkVaccine.trim(),
        event_date: bulkDate,
        record_status: 'done',
      },
    ])
  }

  return {
    calendarQuery,
    eventsQuery,
    overdueQuery,
    employeesQuery,
    cardQuery,
    bulkMutation,
    patchStatus,
    submitBulk,
    wordMutation,
    excelMutation,
  }
}
