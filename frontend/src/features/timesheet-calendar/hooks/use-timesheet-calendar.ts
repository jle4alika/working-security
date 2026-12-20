import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { fetchEmployees } from '@/entities/employee'
import { exportT13, fetchTimesheetGrid, upsertTimesheetCells } from '@/entities/timesheet'
import { downloadAuthenticatedFile } from '@/shared/api/download-file'

export function useTimesheetCalendar(orgId: string, year: number, month: number) {
  const queryClient = useQueryClient()

  const employeesQuery = useQuery({
    queryKey: ['employees', orgId],
    queryFn: () => fetchEmployees(orgId),
  })

  const gridQuery = useQuery({
    queryKey: ['m07', orgId, 'grid', year, month],
    queryFn: () => fetchTimesheetGrid(orgId, year, month),
  })

  const saveCellMutation = useMutation({
    mutationFn: ({
      employeeId,
      day,
      timeCode,
    }: {
      employeeId: string
      day: number
      timeCode: string
    }) => {
      const cell_date = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`
      return upsertTimesheetCells(orgId, [
        { employee_id: employeeId, cell_date, time_code: timeCode.trim() || 'Я' },
      ])
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['m07', orgId, 'grid', year, month] })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const exportMutation = useMutation({
    mutationFn: () => exportT13(orgId, year, month, true),
    onSuccess: async (payload) => {
      toast.success(`Т-13: ${(payload.rows ?? []).length} строк`)
      if (payload.download_path) {
        try {
          await downloadAuthenticatedFile(payload.download_path, `t13-${year}-${month}.xlsx`)
        } catch (e) {
          toast.error(e instanceof Error ? e.message : 'Не удалось скачать файл')
        }
      }
    },
    onError: (e: Error) => toast.error(e.message),
  })

  return { employeesQuery, gridQuery, saveCellMutation, exportMutation }
}
