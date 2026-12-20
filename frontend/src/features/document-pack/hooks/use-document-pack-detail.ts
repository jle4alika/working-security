import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import {
  fetchDeliverables,
  fetchDocumentPackRun,
  generateDocumentPack,
  uploadQuestionnaire,
} from '@/entities/document-pack'
import { asStringList, type QuestionnaireSheets } from '@/features/document-pack/lib/questionnaire'
import { downloadOrgFile } from '@/shared/api/files-api'
import { pollDocumentJob } from '@/shared/api/jobs-api'
import { ROUTES } from '@/shared/config/routes'
import { readableError } from '@/shared/lib/ru-labels'

type UseDocumentPackDetailArgs = {
  orgId: string
  runId: string | undefined
  includeReadme: boolean
  setGaps: (gaps: string[]) => void
  setBuilding: (value: boolean) => void
}

export function useDocumentPackDetail({
  orgId,
  runId,
  includeReadme,
  setGaps,
  setBuilding,
}: UseDocumentPackDetailArgs) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const runKey = ['document-pack', 'run', orgId, runId] as const

  const runQuery = useQuery({
    queryKey: runKey,
    queryFn: () => fetchDocumentPackRun(orgId, runId!),
    enabled: Boolean(orgId && runId),
  })

  const deliverablesQuery = useQuery({
    queryKey: ['document-pack', 'deliverables', orgId],
    queryFn: () => fetchDeliverables(orgId),
    enabled: Boolean(orgId),
  })

  const saveQuestionnaire = useMutation({
    mutationFn: (sheets: QuestionnaireSheets) => uploadQuestionnaire(orgId, sheets),
    onSuccess: (result) => {
      const gaps = asStringList(result?.gaps)
      setGaps(gaps)
      const nextId = typeof result?.run_id === 'string' ? result.run_id : ''
      if (nextId && nextId !== runId) {
        toast.success(
          gaps.length === 0
            ? 'Анкета сохранена. Открыта новая сборка.'
            : 'Анкета сохранена с пробелами. Открыта новая сборка.',
        )
        navigate(ROUTES.cabinetM04Detail(orgId, nextId))
        return
      }
      toast.success(gaps.length === 0 ? 'Анкета заполнена' : 'Анкета сохранена, есть пробелы')
      void queryClient.invalidateQueries({ queryKey: runKey })
    },
    onError: (err: Error) =>
      toast.error(readableError(err, 'Не удалось сохранить анкету. Проверьте поля и повторите.')),
  })

  const buildZip = useMutation({
    mutationFn: async (sheets: QuestionnaireSheets) => {
      setBuilding(true)
      const gen = await generateDocumentPack(orgId, {
        run_id: runId,
        questionnaire: sheets,
        include_readme_docx: includeReadme,
      })
      const taskId = gen?.task_id
      if (!taskId) {
        throw new Error('Сервер не вернул номер задачи сборки.')
      }
      const job = await pollDocumentJob(orgId, taskId)
      if (!job?.file_id) {
        throw new Error('Архив не готов')
      }
      await downloadOrgFile(orgId, job.file_id, `пакет-документов-${runId}.zip`)
      setGaps(asStringList(gen?.gaps))
      return gen
    },
    onSuccess: () => {
      toast.success('Архив ZIP скачан')
      void queryClient.invalidateQueries({ queryKey: runKey })
    },
    onError: (err: Error) =>
      toast.error(readableError(err, 'Не удалось собрать архив. Проверьте анкету и повторите.')),
    onSettled: () => setBuilding(false),
  })

  return { runQuery, deliverablesQuery, saveQuestionnaire, buildZip }
}
