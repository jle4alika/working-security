import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { readFileAsBase64 } from '@/shared/lib/read-file-b64'
import { readableError } from '@/shared/lib/ru-labels'

import {
  commitSoutImport,
  createSoutImport,
  downloadSoutWorkplaceExcel,
  downloadSoutWorkplaceWord,
  fetchSoutImport,
  fetchSoutWorkplaces,
  patchSoutImportMapping,
  type SoutImportJob,
} from '@/entities/sout'
import { downloadFgisXml } from '@/shared/api/file-download'

type UseSoutArgs = {
  orgId: string
  importTitle: string
  useStub: boolean
  importFile: File | null
  activeJobId: string | null
  columnMapping: Record<string, string>
  onImportCreated: (job: SoutImportJob) => void
}

export function useSout({
  orgId,
  importTitle,
  useStub,
  importFile,
  activeJobId,
  columnMapping,
  onImportCreated,
}: UseSoutArgs) {
  const queryClient = useQueryClient()

  const workplacesQuery = useQuery({
    queryKey: ['sout', orgId],
    queryFn: () => fetchSoutWorkplaces(orgId),
    enabled: Boolean(orgId),
  })

  const jobQuery = useQuery({
    queryKey: ['sout-import', orgId, activeJobId],
    queryFn: () => fetchSoutImport(orgId, activeJobId!),
    enabled: Boolean(orgId && activeJobId),
  })

  const startImportMutation = useMutation({
    mutationFn: async () => {
      if (useStub) {
        return createSoutImport(orgId, {
          title: importTitle.trim(),
          source_type: 'stub',
          use_stub_file: true,
        })
      }
      if (!importFile) {
        throw new Error('Выберите CSV-файл или отметьте пример без своего файла.')
      }
      const name = importFile.name.toLowerCase()
      if (name.endsWith('.xls') && !name.endsWith('.xlsx')) {
        throw new Error('Формат .xls не принимается. Сохраните таблицу как CSV.')
      }
      if (!name.endsWith('.csv')) {
        throw new Error('Сервер разбирает только CSV в кодировке UTF-8.')
      }
      const file_b64 = await readFileAsBase64(importFile)
      return createSoutImport(orgId, {
        title: importTitle.trim(),
        source_type: 'csv',
        file_b64,
        use_stub_file: false,
      })
    },
    onSuccess: (job) => {
      toast.success('Импорт создан, настройте сопоставление столбцов')
      onImportCreated(job)
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось создать импорт СОУТ.')),
  })

  const saveMappingMutation = useMutation({
    mutationFn: () => patchSoutImportMapping(orgId, activeJobId!, columnMapping),
    onSuccess: () => {
      toast.success('Сопоставление сохранено')
      void queryClient.invalidateQueries({ queryKey: ['sout-import', orgId, activeJobId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось сохранить сопоставление столбцов.')),
  })

  const commitMutation = useMutation({
    mutationFn: () => commitSoutImport(orgId, activeJobId!),
    onSuccess: (result) => {
      toast.success(`Импорт зафиксирован: ${result.workplaces_created} мест`)
      void queryClient.invalidateQueries({ queryKey: ['sout', orgId] })
      void queryClient.invalidateQueries({ queryKey: ['sout-import', orgId, activeJobId] })
    },
    onError: (error: Error) => toast.error(error.message),
  })

  const fgisMutation = useMutation({
    mutationFn: () => downloadFgisXml(orgId),
    onSuccess: () => toast.success('Файл для ФГИС СОУТ сохранён'),
    onError: (error: Error) => toast.error(error.message),
  })

  const wordMutation = useMutation({
    mutationFn: (workplaceId: string) => downloadSoutWorkplaceWord(orgId, workplaceId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (workplaceId: string) => downloadSoutWorkplaceExcel(orgId, workplaceId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return {
    workplacesQuery,
    jobQuery,
    startImportMutation,
    saveMappingMutation,
    commitMutation,
    fgisMutation,
    wordMutation,
    excelMutation,
  }
}
