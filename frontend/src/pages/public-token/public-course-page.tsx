import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import type { CourseChatMessage } from '@/entities/chatbot-courses'
import { usePublicCourseDialog } from '@/features/public-share'
import { ROUTES } from '@/shared/config/routes'
import { readableError } from '@/shared/lib/ru-labels'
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

  const dialog = usePublicCourseDialog(token, learnerName)

  if (!token) {
    return (
      <main className="mx-auto max-w-lg p-6">
        <p className="text-sm text-muted-foreground">Некорректная ссылка курса.</p>
      </main>
    )
  }

  function remember(next: CourseChatMessage[] | undefined) {
    setMessages(Array.isArray(next) ? next.filter((item) => item.text?.trim()) : [])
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
                    { onSuccess: (data) => remember(data.messages) },
                  )
                }}
              >
                {dialog.isPending ? 'Открываем курс…' : 'Начать курс'}
              </Button>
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
                {dialog.isPending ? (
                  <p className="text-sm text-muted-foreground">Ответ готовится…</p>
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
                    { onSuccess: (data) => remember(data.messages) },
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
              {readableError(
                dialog.error,
                'Не удалось получить ответ курса. Проверьте ссылку или попросите новую.',
              )}
            </p>
          ) : null}
        </CardContent>
      </Card>
    </main>
  )
}
