import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { usePublicExamFinish, usePublicExamStart } from '@/features/public-share'
import { ROUTES } from '@/shared/config/routes'
import { statusLabel } from '@/shared/lib/ru-labels'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

export function PublicExamPage() {
  const { token } = useParams<{ token: string }>()
  const [learnerName, setLearnerName] = useState('')
  const [answers, setAnswers] = useState<Record<string, string>>({})

  const start = usePublicExamStart(token, learnerName)
  const finish = usePublicExamFinish(token)
  const questions = start.data?.questions ?? []
  const answeredCount = questions.filter((question) => answers[question.id]).length
  const canFinish = Boolean(start.data?.attempt_id) && questions.length > 0 && answeredCount === questions.length

  if (!token) {
    return (
      <main className="mx-auto max-w-lg p-6">
        <p className="text-sm text-muted-foreground">Некорректная ссылка экзамена.</p>
      </main>
    )
  }

  return (
    <main className="mx-auto flex min-h-svh max-w-2xl flex-col justify-center gap-4 p-6">
      <div className="text-center text-sm">
        <Link to={ROUTES.home} className="text-muted-foreground underline-offset-4 hover:underline">
          Рабочая безопасность
        </Link>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Экзамен</CardTitle>
          <CardDescription>
            Введите ФИО, ответьте на вопросы и отправьте попытку без входа в кабинет.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {finish.data ? (
            <Alert>
              <AlertTitle>{finish.data.passed ? 'Экзамен сдан' : 'Экзамен не сдан'}</AlertTitle>
              <AlertDescription className="flex flex-col gap-1">
                <span>{finish.data.session_title || 'Экзамен'}</span>
                <span>
                  Результат: {finish.data.score} из {finish.data.total} ({finish.data.percent}%).
                </span>
                <span>Порог прохождения: {finish.data.passing_percent}%.</span>
                <span>Состояние: {statusLabel(finish.data.status)}</span>
              </AlertDescription>
            </Alert>
          ) : start.data ? (
            <>
              <Alert>
                <AlertTitle>{start.data.session_title || 'Экзамен'}</AlertTitle>
                <AlertDescription className="flex flex-col gap-1">
                  <span>{start.data.bank_title || 'Банк вопросов'}</span>
                  <span>
                    Ответьте на все вопросы: {answeredCount} из {questions.length}. Порог:{' '}
                    {start.data.passing_percent}%.
                  </span>
                </AlertDescription>
              </Alert>

              <div className="flex flex-col gap-4">
                {questions.map((question, questionIndex) => (
                  <Card key={question.id} className="border-muted">
                    <CardHeader>
                      <CardTitle className="text-base">
                        {questionIndex + 1}. {question.text}
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="flex flex-col gap-3">
                      {question.options.map((option) => (
                        <label
                          key={option.id}
                          className="flex cursor-pointer items-start gap-3 rounded-md border p-3 text-sm transition-colors hover:bg-muted/50"
                        >
                          <input
                            type="radio"
                            name={question.id}
                            value={option.id}
                            checked={answers[question.id] === option.id}
                            className="mt-1"
                            onChange={() =>
                              setAnswers((current) => ({ ...current, [question.id]: option.id }))
                            }
                          />
                          <span>{option.text}</span>
                        </label>
                      ))}
                    </CardContent>
                  </Card>
                ))}
              </div>

              <Button
                type="button"
                className="w-full"
                disabled={!canFinish || finish.isPending}
                onClick={() =>
                  finish.mutate({
                    attemptId: start.data!.attempt_id,
                    answers: Object.entries(answers).map(([question_id, option_id]) => ({
                      question_id,
                      option_id,
                    })),
                  })
                }
              >
                Отправить ответы
              </Button>
            </>
          ) : (
            <>
              <div className="flex flex-col gap-2">
                <Label htmlFor="learner-name">ФИО</Label>
                <Input
                  id="learner-name"
                  autoComplete="name"
                  value={learnerName}
                  onChange={(e) => setLearnerName(e.target.value)}
                />
              </div>
              <Button
                type="button"
                className="w-full"
                disabled={!learnerName.trim() || start.isPending}
                onClick={() => {
                  setAnswers({})
                  start.mutate()
                }}
              >
                Начать экзамен
              </Button>
            </>
          )}
          {start.error ? (
            <p className="text-sm text-destructive">
              <UserFacingError
                error={start.error}
                fallback="Не удалось начать экзамен. Проверьте ссылку или попросите новую у специалиста."
              />
            </p>
          ) : null}
          {finish.error ? (
            <p className="text-sm text-destructive">
              <UserFacingError
                error={finish.error}
                fallback="Не удалось отправить ответы. Проверьте заполнение и повторите попытку."
              />
            </p>
          ) : null}
        </CardContent>
      </Card>
    </main>
  )
}