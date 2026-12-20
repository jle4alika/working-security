import { useLegalDocuments } from '@/features/public-legal'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Card, CardContent } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

const SLUG_LABELS: Record<string, string> = {
  privacy_policy: 'Политика конфиденциальности',
  consent: 'Согласие на обработку ПДн',
  user_agreement: 'Пользовательское соглашение',
  offer: 'Оферта',
  processing_order: 'Поручение на обработку',
  security_measures: 'Меры защиты',
  cookie_policy: 'Политика использования файлов cookie',
  mailing: 'Рассылка',
  third_party: 'Передача третьим лицам',
}

function slugLabel(slug: string) {
  return SLUG_LABELS[slug] ?? slug
}

export function LegalDocumentsPage() {
  const query = useLegalDocuments()

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6 px-4 py-16 md:px-8">
      <IntegrationHeader />
      {query.isLoading ? <Skeleton className="h-48 w-full rounded-xl" /> : null}
      {query.isError ? (
        <Alert variant="destructive">
          <AlertTitle>Документы недоступны</AlertTitle>
          <AlertDescription>
            Не удалось загрузить документы. Обновите страницу чуть позже.
          </AlertDescription>
        </Alert>
      ) : null}
      {query.data ? (
        <Card className="shadow-elevated">
        <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Документ</TableHead>
              <TableHead>Версия</TableHead>
              <TableHead>Ссылка</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {query.data.length === 0 ? (
              <TableRow>
                <TableCell colSpan={3} className="text-muted-foreground">
                  Документы ещё не опубликованы. Зайдите позже или напишите оператору платформы.
                </TableCell>
              </TableRow>
            ) : (
              query.data.map((row) => (
                <TableRow key={row.id}>
                  <TableCell>{slugLabel(row.slug)}</TableCell>
                  <TableCell>{row.version}</TableCell>
                  <TableCell>
                    <a
                      href={row.url}
                      className="text-primary text-sm hover:underline"
                      target="_blank"
                      rel="noreferrer"
                    >
                      Открыть
                    </a>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
        </CardContent>
        </Card>
      ) : null}
    </div>
  )
}

function IntegrationHeader() {
  return (
    <div className="flex flex-col gap-2">
      <p className="text-sm font-medium text-primary">Сервис</p>
      <h1 className="text-3xl font-semibold tracking-tight">Юридические документы</h1>
      <p className="max-w-2xl text-sm leading-relaxed text-muted-foreground">
        Актуальные версии документов оператора платформы. Тексты предоставляет заказчик.
      </p>
    </div>
  )
}