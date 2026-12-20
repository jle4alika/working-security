import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'

type AugustDeadlineBannerProps = {
  reportDeadline: string | null
}

function daysUntil(isoDate: string): number | null {
  const target = new Date(isoDate.slice(0, 10))
  if (Number.isNaN(target.getTime())) return null
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  target.setHours(0, 0, 0, 0)
  return Math.ceil((target.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
}

export function AugustDeadlineBanner({ reportDeadline }: AugustDeadlineBannerProps) {
  if (!reportDeadline) return null
  const deadline = reportDeadline
  const days = daysUntil(deadline)

  return (
    <Alert>
      <AlertTitle>Отчёт в СФР до 1 августа</AlertTitle>
      <AlertDescription>
        Крайний срок по кейсу: {deadline.slice(0, 10)}
        {days != null ? (
          <span>
            {' '}
            — {days >= 0 ? `осталось ${days} дн.` : `просрочено на ${Math.abs(days)} дн.`}
          </span>
        ) : null}
      </AlertDescription>
    </Alert>
  )
}