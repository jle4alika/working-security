import { type ReactNode, useState } from 'react'

import type { SubscriptionMe } from '@/entities/subscription'
import { useChatbotCourses } from '@/features/chatbot-courses'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleCabinetShell } from '@/features/module-access/ui/module-cabinet-shell'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Textarea } from '@/shared/ui/textarea'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard, MotionTableRow } from '@/shared/ui/visual-states'

type Props = {
  orgId: string
  subscription?: SubscriptionMe
}

export function M20ChatbotPage({ orgId, subscription }: Props) {
  const [title, setTitle] = useState('')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [prompt, setPrompt] = useState('')
  const [draftText, setDraftText] = useState<string | null>(null)
  const [draftIsStub, setDraftIsStub] = useState(false)
  const [publicUrl, setPublicUrl] = useState<string | null>(null)

  const { coursesQuery, create, aiDraft, publish, publicLink, wordMutation, excelMutation } =
    useChatbotCourses({
    orgId,
    selectedId,
    prompt,
    draftText,
    onCreated: (course) => {
      setTitle('')
      setSelectedId(course.id)
    },
    onDraft: (draft) => {
      setDraftText(draft.text)
      setDraftIsStub(draft.isStub)
    },
    onPublicUrl: setPublicUrl,
  })

  const selected = coursesQuery.data?.find((c) => c.id === selectedId)

  return (
    <ModuleCabinetShell
      code="M20"
      orgId={orgId}
      subscription={subscription}
      moduleForbidden={coursesQuery.moduleForbidden}
      isLoading={coursesQuery.isLoading}
    >
      <p className="text-sm text-muted-foreground">
        Курсы чат-бота: черновик от LLM (только для специалиста), публикация и ссылка для работников.
      </p>

      <Card>
        <CardHeader>
          <CardTitle>Новый курс</CardTitle>
          <CardDescription>Черновик можно доработать через LLM и опубликовать для работников.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3 sm:flex-row">
          <Input
            className="max-w-sm"
            placeholder="Название курса"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <Button
            type="button"
            disabled={!title.trim() || create.isPending}
            onClick={() => create.mutate(title.trim())}
          >
            Создать курс
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Курсы</CardTitle>
          <CardDescription>{coursesQuery.data?.length ?? 0} записей для чат-бота</CardDescription>
        </CardHeader>
        <CardContent>
          {(coursesQuery.data?.length ?? 0) === 0 ? (
            <EmptyStateCard title="Курсов пока нет" description="Создайте первый курс и подготовьте публичную ссылку." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Курс</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead className="text-right">Действия</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(coursesQuery.data ?? []).map((course, index) => (
                  <MotionTableRow key={course.id} index={index}>
                    <TableCell className="font-medium">{course.title}</TableCell>
                    <TableCell>
                      <Badge variant={course.status === 'published' ? 'secondary' : 'outline'}>
                        {statusLabel(course.status)}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex flex-wrap justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant={selectedId === course.id ? 'secondary' : 'outline'}
                          onClick={() => {
                            setSelectedId(course.id)
                            setDraftText(null)
                            setDraftIsStub(false)
                            setPublicUrl(null)
                          }}
                        >
                          Выбрать
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={wordMutation.isPending}
                          onClick={() => wordMutation.mutate(course.id)}
                        >
                          Скачать документ
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={excelMutation.isPending}
                          onClick={() => excelMutation.mutate(course.id)}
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
          {(coursesQuery.data?.length ?? 0) > 0 ? <GeneratedFileNote /> : null}
        </CardContent>
      </Card>

      {selected ? (
        <CourseEditorPanel title={selected.title}>
          <div className="flex flex-col gap-2">
            <label className="text-sm font-medium" htmlFor="ai-prompt">
              Черновик урока (LLM)
            </label>
            <Textarea
              id="ai-prompt"
              rows={3}
              placeholder="Опишите тему урока для генератора…"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <Button
              type="button"
              variant="outline"
              disabled={!prompt.trim() || aiDraft.isPending}
              onClick={() => aiDraft.mutate()}
            >
              Запросить черновик
            </Button>
            {draftText ? (
              <Alert>
                <AlertTitle>
                  {draftIsStub
                    ? 'Черновик без внешней модели — проверьте текст перед публикацией'
                    : 'Черновик модели — не виден работнику до публикации'}
                </AlertTitle>
                <AlertDescription className="whitespace-pre-wrap">{draftText}</AlertDescription>
              </Alert>
            ) : null}
          </div>

          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              disabled={publish.isPending || !draftText?.trim()}
              onClick={() => publish.mutate()}
            >
              Опубликовать курс
            </Button>
            <Button
              type="button"
              variant="outline"
              disabled={selected.status !== 'published' || publicLink.isPending}
              onClick={() => publicLink.mutate()}
            >
              Публичная ссылка
            </Button>
          </div>

          {aiDraft.error ? (
            <p className="text-sm text-destructive">{aiDraft.error.message}</p>
          ) : null}
          {publish.error ? (
            <p className="text-sm text-destructive">{publish.error.message}</p>
          ) : null}
          {publicLink.error ? (
            <p className="text-sm text-destructive">{publicLink.error.message}</p>
          ) : null}

          {publicUrl ? (
            <Alert>
              <AlertTitle>Ссылка для обучения</AlertTitle>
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
        </CourseEditorPanel>
      ) : null}
    </ModuleCabinetShell>
  )
}

function CourseEditorPanel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Редактор: {title}</CardTitle>
        <CardDescription>Черновик, публикация и публичная ссылка курса.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">{children}</CardContent>
    </Card>
  )
}