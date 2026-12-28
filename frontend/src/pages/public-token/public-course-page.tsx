import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import type { AgentStep, ChatCitation, CourseChatMessage } from '@/entities/chatbot-courses'
import { AgentStepsTimeline } from '@/features/chatbot-courses'
import { usePublicCourseDialog } from '@/features/public-share'
import { ROUTES } from '@/shared/config/routes'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

function chatRoleLabel(role: string): string {
  return role === 'user' ? 'Вы' : 'Курс'
}

export function PublicCoursePage() {
  const { token } = useParams<{ token: string }>()
  const [learnerName, setLearnerName] = useState('')
  const [started, setStarted] = useState(false)
  const [draft, setDraft] = useState('')
  const [messages, setMessages] = useState<CourseChatMessage[]>([])
  const [steps, setSteps] = useState<AgentStep[]>([])
  const [citations, setCitations] = useState<ChatCitation[]>([])

  const dialog = usePublicCourseDialog(token, learnerName)

  if (!token) {
    return (
      <main className="mx-auto max-w-lg p-6">
        <p className="text-sm text-muted-foreground">Некорректная ссылка курса.</p>
      </main>
    )
  }

  function remember(data: {
    messages?: CourseChatMessage[]
    steps?: AgentStep[]
    citations?: ChatCitation[]
  }) {
    setMessages(Array.isArray(data.messages) ? data.messages.filter((item) => item.text?.trim()) : [])
    setSteps(Array.isArray(data.steps) ? data.steps : [])
    setCitations(Array.isArray(data.citations) ? data.citations : [])
  }

  return (
    <main className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-4 p-6">
      <div className="text-center text-sm">
        <Link to={ROUTES.home} className="text-muted-foreground underline-offset-4 hover:underline">
          Рабочая безопасность
        </Link>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Обучение</CardTitle>
          <CardDescription>
            Напишите вопрос по курсу. Ответ опирается на опубликованные шаги.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {!started ? (
            <>
              <div className="flex flex-col gap-2">
                <Label htmlFor="course-learner">ФИО (необязательно)</Label>
                <Input
                  id="course-learner"
                  value={learnerName}
                  onChange={(e) => setLearnerName(e.target.value)}
                />
              </div>
              <Button
                type="button"
                className="w-full"
                disabled={dialog.isPending}
                onClick={() => {
                  setStarted(true)
                  dialog.mutate(
                    { action: 'chat', text: '' },
                    { onSuccess: (data) => remember(data) },
                  )
                }}
              >
                {dialog.isPending ? 'Открываем курс…' : 'Начать курс'}
              </Button>
              {dialog.isPending ? <AgentStepsTimeline pending /> : null}
            </>
          ) : (
            <>
              <div className="flex max-h-96 flex-col gap-3 overflow-y-auto rounded-md border p-3">
                {messages.length === 0 && !dialog.isPending ? (
                  <p className="text-sm text-muted-foreground">Сообщений пока нет. Напишите вопрос.</p>
                ) : null}
                {messages.map((item, index) => (
                  <div
                    key={`${item.role}-${index}`}
                    className={
                      item.role === 'user'
                        ? 'ml-6 rounded-md bg-muted px-3 py-2 text-sm'
                        : 'mr-6 rounded-md border px-3 py-2 text-sm'
                    }
                  >
                    <p className="mb-1 text-xs font-medium text-muted-foreground">
                      {chatRoleLabel(item.role)}
                    </p>
                    <p className="whitespace-pre-wrap">{item.text}</p>
                  </div>
                ))}
                {dialog.isPending ? <AgentStepsTimeline pending /> : null}
                {!dialog.isPending && steps.length > 0 ? <AgentStepsTimeline steps={steps} /> : null}
                {citations.length > 0 ? (
                  <ul className="text-xs text-muted-foreground">
                    {citations.map((item, index) => (
                      <li key={`${item.url}-${index}`}>
                        {item.url ? (
                          <a href={item.url} target="_blank" rel="noreferrer" className="underline">
                            {item.title || item.url}
                          </a>
                        ) : (
                          item.title
                        )}
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
              <form
                className="flex flex-col gap-2"
                onSubmit={(event) => {
                  event.preventDefault()
                  const text = draft.trim()
                  if (!text || dialog.isPending) return
                  setDraft('')
                  dialog.mutate(
                    { action: 'chat', text },
                    { onSuccess: (data) => remember(data) },
                  )
                }}
              >
                <Label htmlFor="course-message">Сообщение</Label>
                <Input
                  id="course-message"
                  value={draft}
                  placeholder="Спросите по шагам курса"
                  disabled={dialog.isPending}
                  onChange={(event) => setDraft(event.target.value)}
                />
                <Button type="submit" className="w-full" disabled={!draft.trim() || dialog.isPending}>
                  Отправить
                </Button>
              </form>
            </>
          )}
          {dialog.error ? (
            <p className="text-sm text-destructive">
              <UserFacingError
                error={dialog.error}
                fallback="Не удалось получить ответ курса. Проверьте ссылку или попросите новую."
              />
            </p>
          ) : null}
        </CardContent>
      </Card>
    </main>
  )
}
