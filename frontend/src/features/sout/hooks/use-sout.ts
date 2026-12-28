import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { readFileAsBase64 } from '@/shared/lib/read-file-b64'
import { readableError } from '@/shared/lib/ru-labels'

import {
  commitSoutImport,
  createSoutImport,
  createSoutWorkplace,
  downloadSoutWorkplaceExcel,
  downloadSoutWorkplaceWord,
  fetchSoutImport,
  fetchSoutWorkplaces,
  patchSoutImportMapping,
  patchSoutWorkplace,
  type SoutImportJob,
  type SoutWorkplace,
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
  manualTitle: string
  manualNumber: string
  manualFactorGroup: string
  manualAssessmentClass: string
  selectedWorkplaceId: string | null
  editTitle: string
  editNumber: string
  editFactorGroup: string
  editAssessmentClass: string
  onWorkplaceCreated: () => void
}

export function useSout({
  orgId,
  importTitle,
  useStub,
  importFile,
  activeJobId,
  columnMapping,
  onImportCreated,
  manualTitle,
  manualNumber,
  manualFactorGroup,
  manualAssessmentClass,
  selectedWorkplaceId,
  editTitle,
  editNumber,
  editFactorGroup,
  editAssessmentClass,
  onWorkplaceCreated,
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

  const parseOptionalInt = (raw: string, label: string): number | undefined => {
    const trimmed = raw.trim()
    if (!trimmed) return undefined
    const value = Number.parseInt(trimmed, 10)
    if (!Number.isInteger(value)) {
      throw new Error(`Укажите целое число в поле «${label}».`)
    }
    return value
  }

  const createWorkplaceMutation = useMutation({
    mutationFn: async () => {
      if (!manualTitle.trim()) {
        throw new Error('Укажите название рабочего места.')
      }
      const factor_group = parseOptionalInt(manualFactorGroup, 'Группа факторов')
      const assessment_class = parseOptionalInt(manualAssessmentClass, 'Класс условий труда')
      return createSoutWorkplace(orgId, {
        title: manualTitle.trim(),
        payload: {
          workplace_number: manualNumber.trim() || undefined,
          factor_group,
          assessment_class,
        },
      })
    },
    onSuccess: () => {
      toast.success('Рабочее место добавлено')
      onWorkplaceCreated()
      void queryClient.invalidateQueries({ queryKey: ['sout', orgId] })
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось создать рабочее место.')),
  })

  const patchWorkplaceMutation = useMutation({
    mutationFn: async () => {
      if (!selectedWorkplaceId) {
        throw new Error('Выберите рабочее место в таблице.')
      }
      const factor_group = parseOptionalInt(editFactorGroup, 'Группа факторов')
      const assessment_class = parseOptionalInt(editAssessmentClass, 'Класс условий труда')
      return patchSoutWorkplace(orgId, selectedWorkplaceId, {
        title: editTitle.trim() || undefined,
        workplace_number: editNumber.trim() || undefined,
        factor_group: factor_group ?? null,
        assessment_class: assessment_class ?? null,
      })
    },
    onSuccess: (row: SoutWorkplace) => {
      toast.success('Карточка рабочего места сохранена')
      queryClient.setQueryData<SoutWorkplace[]>(['sout', orgId], (prev) =>
        (prev ?? []).map((item) => (item.id === row.id ? row : item)),
      )
    },
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось сохранить рабочее место.')),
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
    createWorkplaceMutation,
    patchWorkplaceMutation,
    fgisMutation,
    wordMutation,
    excelMutation,
  }
}
