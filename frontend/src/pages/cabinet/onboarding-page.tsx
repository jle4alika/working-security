import { useCabinetOnboarding } from '@/features/cabinet-onboarding'
import type { ModuleCode } from '@/shared/config/modules'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'

export function OnboardingPage() {
  const {
    step,
    moduleCode,
    setModuleCode,
    orgName,
    setOrgName,
    error,
    pending,
    submit,
    selectableModules,
  } = useCabinetOnboarding()

  return (
    <main className="mx-auto flex min-h-svh max-w-2xl flex-col justify-center gap-4 p-4 md:p-8">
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
              <ToggleGroup
                type="single"
                value={moduleCode}
                onValueChange={(value) => setModuleCode((value as ModuleCode) || '')}
                className="flex flex-wrap justify-start gap-2"
              >
                {selectableModules.map((module) => (
                  <ToggleGroupItem
                    key={module.code}
                    value={module.code}
                    className="h-auto min-h-10 whitespace-normal px-3 py-2 text-left text-sm"
                  >
                    {module.code} — {module.title}
                  </ToggleGroupItem>
                ))}
              </ToggleGroup>
            </div>
          ) : null}
          {step === 3 ? (
            <FieldGroup>
              <Field>
                <FieldLabel htmlFor="org-name">Название организации</FieldLabel>
                <Input
                  id="org-name"
                  required
                  value={orgName}
                  onChange={(event) => setOrgName(event.target.value)}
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
