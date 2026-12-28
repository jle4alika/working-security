import { useCabinetOnboarding } from '@/features/cabinet-onboarding'
import type { ModuleCode } from '@/shared/config/modules'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { SelectableCardGrid } from '@/shared/ui/selectable-card-grid'

export function OnboardingPage() {
  const {
    step,
    moduleCode,
    setModuleCode,
    orgName,
    setOrgName,
    orgInn,
    setOrgInn,
    orgDirector,
    setOrgDirector,
    error,
    pending,
    submit,
    selectableModules,
  } = useCabinetOnboarding()

  return (
    <main className="mx-auto flex min-h-svh max-w-3xl flex-col justify-center gap-4 p-4 md:p-8">
      <Card>
        <CardHeader>
          <CardTitle>Настройка кабинета</CardTitle>
          <CardDescription>
            Шаг {step} из 3 — пробный период, модуль и организация
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {step === 1 ? (
            <p className="text-sm text-muted-foreground">
              Откроем пробный период на 14 дней. Сразу доступны «Работники и обучение» и «Пульт специалиста».
            </p>
          ) : null}
          {step === 2 ? (
            <div className="flex flex-col gap-3">
              <p className="text-sm text-muted-foreground">
                Выберите ещё один модуль на пробный период. «Работники и обучение» и «Пульт специалиста» уже включены.
              </p>
              <SelectableCardGrid
                aria-label="Модуль на пробный период"
                value={moduleCode}
                onValueChange={(next) => setModuleCode(next as ModuleCode)}
                options={selectableModules.map((module) => ({
                  value: module.code,
                  description: module.code,
                  title: module.title,
                  extended: module.isExtended,
                }))}
              />
            </div>
          ) : null}
          {step === 3 ? (
            <FieldGroup>
              <p className="text-sm text-muted-foreground">
                Название обязательно. ИНН и руководитель попадут в реквизиты для выгрузок; остальное можно дописать
                на главной странице кабинета после входа.
              </p>
              <Field>
                <FieldLabel htmlFor="org-name">Название организации</FieldLabel>
                <Input
                  id="org-name"
                  required
                  value={orgName}
                  onChange={(event) => setOrgName(event.target.value)}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="org-inn">ИНН (необязательно)</FieldLabel>
                <Input
                  id="org-inn"
                  inputMode="numeric"
                  maxLength={12}
                  value={orgInn}
                  onChange={(event) => setOrgInn(event.target.value)}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="org-director">Руководитель, ФИО (необязательно)</FieldLabel>
                <Input
                  id="org-director"
                  value={orgDirector}
                  onChange={(event) => setOrgDirector(event.target.value)}
                />
              </Field>
            </FieldGroup>
          ) : null}
          {error ? (
            <Alert variant="destructive">
              <AlertTitle>Ошибка</AlertTitle>
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          ) : null}
          <Button type="button" disabled={pending} onClick={submit}>
            {pending
              ? 'Подождите…'
              : step === 1
                ? 'Начать пробный период'
                : step === 2
                  ? 'Сохранить модуль'
                  : 'Создать организацию'}
          </Button>
        </CardContent>
      </Card>
    </main>
  )
}
