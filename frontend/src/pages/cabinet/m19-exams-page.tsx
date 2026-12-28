import { useState } from 'react'

import type { SubscriptionMe } from '@/entities/subscription'
import { useExams } from '@/features/exams'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleCabinetShell } from '@/features/module-access/ui/module-cabinet-shell'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { EmptyStateCard, MotionTableRow } from '@/shared/ui/visual-states'

type Props = {
  orgId: string
  subscription?: SubscriptionMe
}

function examBankLabel(payload: Record<string, unknown> | undefined): string {
  const bank = payload?.question_bank
  if (bank && typeof bank === 'object') {
    const title = (bank as { title?: unknown }).title
    if (typeof title === 'string' && title.trim()) return title
  }
  if (payload?.bank_code === 'demo_ot' || !payload?.question_bank) return 'Демо-банк: охрана труда'
  return 'Банк вопросов'
}

function examQuestionsCount(payload: Record<string, unknown> | undefined): number {
  const bank = payload?.question_bank
  const questions = bank && typeof bank === 'object' ? (bank as { questions?: unknown }).questions : null
  if (Array.isArray(questions) && questions.length > 0) return questions.length
  return 3
}

export function M19ExamsPage({ orgId, subscription }: Props) {
  const [title, setTitle] = useState('')
  const [publicUrl, setPublicUrl] = useState<string | null>(null)

  const { examsQuery, create, publicLink, wordMutation, excelMutation } = useExams({
    orgId,
    onCreated: () => setTitle(''),
    onPublicUrl: setPublicUrl,
  })

  return (
    <ModuleCabinetShell
      code="M19"
      orgId={orgId}
      subscription={subscription}
      moduleForbidden={examsQuery.moduleForbidden}
      isLoading={examsQuery.isLoading}
    >
      <p className="text-sm text-muted-foreground">
        Сессии и публичная ссылка для работника без входа в кабинет. Новая сессия создаётся с
        демо-банком вопросов по охране труда, ответы проверяются автоматически после отправки.
      </p>

      <Card>
        <CardHeader>
          <CardTitle>Новая экзаменационная сессия</CardTitle>
          <CardDescription>
            Создайте сессию, привязанную к демо-банку «Охрана труда», и выдайте публичную ссылку.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row">
          <Input
            className="max-w-sm"
            placeholder="Название сессии"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <Button
            type="button"
            disabled={!title.trim() || create.isPending}
            onClick={() => create.mutate(title.trim())}
          >
            Создать сессию
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Сессии</CardTitle>
          <CardDescription>{examsQuery.data?.length ?? 0} активных записей</CardDescription>
        </CardHeader>
        <CardContent>
          {(examsQuery.data?.length ?? 0) === 0 ? (
            <EmptyStateCard
              title="Сессий пока нет"
              description="Введите название в блоке «Новая экзаменационная сессия» выше и нажмите «Создать сессию»."
            />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Название</TableHead>
                  <TableHead>Банк</TableHead>
                  <TableHead>Вопросы</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead className="text-right">Действия</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(examsQuery.data ?? []).map((exam, index) => (
                  <MotionTableRow key={exam.id} index={index}>
                    <TableCell className="font-medium">{exam.title}</TableCell>
                    <TableCell>{examBankLabel(exam.payload)}</TableCell>
                    <TableCell>{examQuestionsCount(exam.payload)}</TableCell>
                    <TableCell>
                      <Badge variant="secondary">{statusLabel(exam.status)}</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex flex-wrap justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={publicLink.isPending}
                          onClick={() => publicLink.mutate(exam.id)}
                        >
                          Публичная ссылка
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={wordMutation.isPending}
                          onClick={() => wordMutation.mutate(exam.id)}
                        >
                          Скачать документ
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={excelMutation.isPending}
                          onClick={() => excelMutation.mutate(exam.id)}
                        >
                          Скачать таблицу
                        </Button>
                      </div>
                    </TableCell>
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
          {(examsQuery.data?.length ?? 0) > 0 ? <GeneratedFileNote /> : null}
        </CardContent>
      </Card>

      {publicUrl ? (
        <Alert>
          <AlertTitle>Ссылка для экзамена</AlertTitle>
          <AlertDescription className="break-all">
            {publicUrl}
            <div className="mt-2">
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => void navigator.clipboard.writeText(publicUrl)}
              >
                Скопировать
              </Button>
            </div>
          </AlertDescription>
        </Alert>
      ) : null}

      {publicLink.error ? (
        <p className="text-sm text-destructive">
          <UserFacingError error={publicLink.error} fallback="Не удалось получить ссылку на экзамен." />
        </p>
      ) : null}
    </ModuleCabinetShell>
  )
}