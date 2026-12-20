import { useMutation, useQuery } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  applyReferenceImport,
  fetchReferenceImportJob,
  validateReferenceImport,
} from '@/entities/admin'
import { ApiError } from '@/shared/api/client'

import { adminQueryKeys } from '../lib/admin-query-keys'

type ImportArgs = {
  kind: string
  file: File
  editionCode: string
  editionVersion: string
}

export function useAdminReferenceImports(jobId: string) {
  const jobQuery = useQuery({
    queryKey: adminQueryKeys.referenceImportJob(jobId),
    queryFn: () => fetchReferenceImportJob(jobId),
    enabled: Boolean(jobId.trim()),
  })

  const validate = useMutation({
    mutationFn: ({ kind, file, editionCode, editionVersion }: ImportArgs) =>
      validateReferenceImport(kind, file, editionCode, editionVersion),
    onSuccess: (result) => {
      toast.success(result.valid ? 'Файл прошёл проверку' : 'Проверка нашла ошибки')
    },
    onError: (error) => {
      toast.error(error instanceof ApiError ? error.message : 'Не удалось проверить файл')
    },
  })

  const apply = useMutation({
    mutationFn: ({
      kind,
      file,
      editionCode,
      editionVersion,
      dryRun,
    }: ImportArgs & { dryRun: boolean }) =>
      applyReferenceImport(kind, file, editionCode, editionVersion, dryRun),
    onSuccess: (result) => {
      if ('job_id' in result) {
        toast.success(`Задание создано: ${result.status}`)
        return
      }
      toast.success(result.valid ? 'Пробный прогон без записи' : 'Пробный прогон нашёл ошибки')
    },
    onError: (error) => {
      toast.error(error instanceof ApiError ? error.message : 'Не удалось применить импорт')
    },
  })

  return { jobQuery, validate, apply }
}
