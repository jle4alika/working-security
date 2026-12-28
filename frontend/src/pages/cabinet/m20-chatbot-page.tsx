import { type ReactNode, useState } from 'react'

import type { AgentStep, ChatCitation, CourseChatMessage } from '@/entities/chatbot-courses'
import type { SubscriptionMe } from '@/entities/subscription'
import { AgentStepsTimeline, useChatbotCourses } from '@/features/chatbot-courses'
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
import { UserFacingError } from '@/shared/ui/user-facing-error'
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
  const [previewDraft, setPreviewDraft] = useState('')
  const [previewMessages, setPreviewMessages] = useState<CourseChatMessage[]>([])
  const [previewSteps, setPreviewSteps] = useState<AgentStep[]>([])
  const [previewCitations, setPreviewCitations] = useState<ChatCitation[]>([])

  const { coursesQuery, create, aiDraft, publish, publicLink, wordMutation, excelMutation, previewChat } =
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
        Курсы чат-бота: черновик текста с подсказкой ИИ (только для специалиста), публикация и ссылка для работников.
      </p>

      <Card>
        <CardHeader>
          <CardTitle>Новый курс</CardTitle>
          <CardDescription>
            Черновик можно доработать вручную или с подсказкой ИИ и опубликовать для работников.
          </CardDescription>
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
            <EmptyStateCard
              title="Курсов пока нет"
              description="Укажите название в блоке «Новый курс» выше и нажмите «Создать курс»."
            />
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
                            setPreviewDraft('')
                            setPreviewMessages([])
                            setPreviewSteps([])
                            setPreviewCitations([])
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
              Черновик урока (подсказка ИИ)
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
            <p className="text-sm text-destructive">
              <UserFacingError error={aiDraft.error} fallback="Не удалось подготовить черновик. Повторите запрос." />
            </p>
          ) : null}
          {publish.error ? (
            <p className="text-sm text-destructive">
              <UserFacingError error={publish.error} fallback="Не удалось опубликовать курс." />
            </p>
          ) : null}
          {publicLink.error ? (
            <p className="text-sm text-destructive">
              <UserFacingError error={publicLink.error} fallback="Не удалось получить ссылку для работников." />
            </p>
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

          <div className="flex flex-col gap-2">
            <p className="text-sm font-medium">Проверка ответа курса</p>
            <div className="flex max-h-72 flex-col gap-2 overflow-y-auto rounded-md border p-3">
              {previewMessages.length === 0 && !previewChat.isPending ? (
                <p className="text-sm text-muted-foreground">
                  Задайте вопрос как работник. Пока идёт ответ, видны шаги агента.
                </p>
              ) : null}
              {previewMessages.map((item, index) => (
                <div
                  key={`${item.role}-${index}`}
                  className={
                    item.role === 'user'
                      ? 'ml-6 rounded-md bg-muted px-3 py-2 text-sm'
                      : 'mr-6 rounded-md border px-3 py-2 text-sm'
                  }
                >
                  <p className="whitespace-pre-wrap">{item.text}</p>
                </div>
              ))}
              {previewChat.isPending ? <AgentStepsTimeline pending /> : null}
              {!previewChat.isPending && previewSteps.length > 0 ? (
                <AgentStepsTimeline steps={previewSteps} />
              ) : null}
              {previewCitations.length > 0 ? (
                <ul className="text-xs text-muted-foreground">
                  {previewCitations.map((item, index) => (
                    <li key={`${item.url}-${index}`}>{item.title || item.url}</li>
                  ))}
                </ul>
              ) : null}
            </div>
            <form
              className="flex flex-col gap-2 sm:flex-row"
              onSubmit={(event) => {
                event.preventDefault()
                const text = previewDraft.trim()
                if (!text || previewChat.isPending) return
                setPreviewDraft('')
                previewChat.mutate(text, {
                  onSuccess: (data) => {
                    setPreviewMessages(
                      Array.isArray(data.messages)
                        ? data.messages.filter((item) => item.text?.trim())
                        : [],
                    )
                    setPreviewSteps(Array.isArray(data.steps) ? data.steps : [])
                    setPreviewCitations(Array.isArray(data.citations) ? data.citations : [])
                  },
                })
              }}
            >
              <Input
                value={previewDraft}
                placeholder="Вопрос по курсу"
                disabled={previewChat.isPending}
                onChange={(event) => setPreviewDraft(event.target.value)}
              />
              <Button type="submit" disabled={!previewDraft.trim() || previewChat.isPending}>
                Спросить
              </Button>
            </form>
            {previewChat.error ? (
              <p className="text-sm text-destructive">
                <UserFacingError error={previewChat.error} fallback="Не удалось получить ответ. Повторите вопрос." />
              </p>
            ) : null}
          </div>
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