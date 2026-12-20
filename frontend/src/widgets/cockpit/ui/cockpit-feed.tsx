import type { CockpitFeed } from '@/entities/cockpit'
import { cockpitEmptyReasonLabel, cockpitFeedKindLabel } from '@/entities/cockpit'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CockpitFeedPageProps = {
  feed: CockpitFeed
}

function formatOccurred(iso: string): string {
  try {
    return new Intl.DateTimeFormat('ru-RU', {
      dateStyle: 'short',
      timeStyle: 'short',
    }).format(new Date(iso))
  } catch {
    return iso
  }
}

export function CockpitFeedPage({ feed }: CockpitFeedPageProps) {
  const events = feed.events ?? []
  if (events.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Лента за {feed.days} дней</CardTitle>
          <CardDescription>
            {feed.empty_reason
              ? cockpitEmptyReasonLabel(feed.empty_reason)
              : 'Нет данных'}
          </CardDescription>
        </CardHeader>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Лента за {feed.days} дней</CardTitle>
        <CardDescription>События по организациям пользователя</CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Дата</TableHead>
              <TableHead>Тип</TableHead>
              <TableHead>Событие</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {events.map((event) => (
              <TableRow key={event.id}>
                <TableCell className="tabular-nums whitespace-nowrap">
                  {formatOccurred(event.occurred_at)}
                </TableCell>
                <TableCell>
                  <Badge variant="outline">{cockpitFeedKindLabel(event.kind)}</Badge>
                </TableCell>
                <TableCell>{event.title}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}