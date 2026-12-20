import type { BudgetTk225Comparison } from '@/entities/ot-plan'
import { formatKopecks } from '@/shared/lib/format-money'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'

type BudgetRuleIndicatorProps = {
  comparison: BudgetTk225Comparison | undefined
}

export function BudgetRuleIndicator({ comparison }: BudgetRuleIndicatorProps) {
  if (!comparison) {
    return (
      <p className="text-sm text-muted-foreground">
        Укажите фонд оплаты труда и нажмите «Сравнить с 0,2%».
      </p>
    )
  }

  return (
    <Alert variant={comparison.meets_tk225_minimum ? 'default' : 'destructive'}>
      <AlertTitle className="flex flex-wrap items-center gap-2">
        Ст. 225 ТК — не менее 0,2% ФОТ
        <Badge variant={comparison.meets_tk225_minimum ? 'secondary' : 'destructive'}>
          {comparison.meets_tk225_minimum ? 'Норма выполнена' : 'Ниже порога'}
        </Badge>
      </AlertTitle>
      <AlertDescription className="flex flex-col gap-1 text-sm">
        <span>План: {formatKopecks(comparison.planned_kopecks)}</span>
        <span>Порог 0,2%: {formatKopecks(comparison.threshold_kopecks)}</span>
        <span>ФОТ: {formatKopecks(comparison.payroll_kopecks)}</span>
      </AlertDescription>
    </Alert>
  )
}