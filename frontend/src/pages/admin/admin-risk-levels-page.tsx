import { useEffect, useState } from 'react'

import type { RiskLevelThreshold } from '@/entities/admin'
import { useAdminRiskLevels } from '@/features/admin/hooks/use-admin-risk-levels'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { WriteForbiddenAlert } from '@/features/admin/ui/write-forbidden-alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { ListSkeletonCard } from '@/shared/ui/visual-states'

function cloneLevels(levels: RiskLevelThreshold[]): RiskLevelThreshold[] {
  return levels.map((level) => ({ ...level }))
}

function levelError(levels: RiskLevelThreshold[]): string | null {
  for (const level of levels) {
    if (!Number.isInteger(level.min) || !Number.isInteger(level.max)) {
      return 'Границы должны быть целыми числами.'
    }
    if (level.min > level.max) {
      return `У уровня «${level.label || level.code}» нижняя граница больше верхней.`
    }
  }
  return null
}

export function AdminRiskLevelsPage() {
  const { data: user } = useCurrentUser()
  const canWrite = Boolean(user?.is_superuser)
  const [writeForbidden, setWriteForbidden] = useState(false)
  const [draft, setDraft] = useState<RiskLevelThreshold[]>([])
  const [formError, setFormError] = useState<string | null>(null)
  const [hydrated, setHydrated] = useState(false)

  const { query, save } = useAdminRiskLevels(() => setWriteForbidden(true))

  useEffect(() => {
    if (hydrated || !query.data?.levels?.length) return
    setDraft(cloneLevels(query.data.levels))
    setHydrated(true)
  }, [hydrated, query.data])

  if (query.isLoading) {
    return <ListSkeletonCard title="Границы уровней риска" rows={4} />
  }

  if (query.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Ошибка загрузки границ риска</AlertTitle>
        <AlertDescription>
          <UserFacingError error={query.error} fallback="Не удалось загрузить уровни риска. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  const serverDefaults = query.data?.defaults ?? []

  const updateLevel = (code: string, patch: Partial<Pick<RiskLevelThreshold, 'min' | 'max' | 'label'>>) => {
    setDraft((current) =>
      current.map((level) => (level.code === code ? { ...level, ...patch } : level)),
    )
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Границы уровней риска (М10)</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Пороги балла для карт риска. Коды уровней в интерфейсе не редактируются.
        </p>
      </div>

      {draft.length === 0 ? (
        <Alert>
          <AlertTitle>Границ нет</AlertTitle>
          <AlertDescription>Уровни риска не загрузились. Сохранять пока нечего.</AlertDescription>
        </Alert>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Текущие пороги</CardTitle>
            <CardDescription>
              {canWrite
                ? 'Измените подпись и диапазон балла и сохраните.'
                : 'Оператор видит пороги. Сохранение доступно только администратору платформы.'}
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            {draft.map((level) => (
              <FieldGroup key={level.code} className="grid gap-3 md:grid-cols-[8rem_1fr_6rem_6rem]">
                <Field>
                  <FieldLabel>Код</FieldLabel>
                  <Input value={level.code} readOnly />
                </Field>
                <Field>
                  <FieldLabel htmlFor={`risk-label-${level.code}`}>Подпись</FieldLabel>
                  <Input
                    id={`risk-label-${level.code}`}
                    value={level.label}
                    disabled={!canWrite}
                    onChange={(event) => updateLevel(level.code, { label: event.target.value })}
                  />
                </Field>
                <Field>
                  <FieldLabel htmlFor={`risk-min-${level.code}`}>От</FieldLabel>
                  <Input
                    id={`risk-min-${level.code}`}
                    type="number"
                    value={level.min}
                    disabled={!canWrite}
                    onChange={(event) => updateLevel(level.code, { min: Number(event.target.value) })}
                  />
                </Field>
                <Field>
                  <FieldLabel htmlFor={`risk-max-${level.code}`}>До</FieldLabel>
                  <Input
                    id={`risk-max-${level.code}`}
                    type="number"
                    value={level.max}
                    disabled={!canWrite}
                    onChange={(event) => updateLevel(level.code, { max: Number(event.target.value) })}
                  />
                </Field>
              </FieldGroup>
            ))}
            {formError ? (
              <Alert variant="destructive">
                <AlertDescription>{formError}</AlertDescription>
              </Alert>
            ) : null}
            {writeForbidden ? <WriteForbiddenAlert /> : null}
            {canWrite ? (
              <div className="flex flex-wrap gap-2">
                <Button
                  type="button"
                  disabled={save.isPending || draft.length === 0}
                  onClick={() => {
                    const error = levelError(draft)
                    setFormError(error)
                    if (error) return
                    setWriteForbidden(false)
                    save.mutate(draft)
                  }}
                >
                  Сохранить границы
                </Button>
                {serverDefaults.length > 0 ? (
                  <Button
                    type="button"
                    variant="outline"
                    disabled={save.isPending}
                    onClick={() => {
                      setFormError(null)
                      setDraft(cloneLevels(serverDefaults))
                    }}
                  >
                    Подставить значения сервера по умолчанию
                  </Button>
                ) : null}
              </div>
            ) : null}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
