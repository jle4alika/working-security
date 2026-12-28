import { Link, useSearchParams } from 'react-router-dom'

import { MODULE_DEFINITIONS } from '@/shared/config/modules'
import { ROUTES } from '@/shared/config/routes'

import type { DocumentFormCatalogItem } from '@/entities/public-document-forms'
import { useDocumentFormsCatalog } from '@/features/public-document-forms'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { Card, CardContent } from '@/shared/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { EmptyStateCard, ListSkeletonCard } from '@/shared/ui/visual-states'

function uniqueModuleCodes(items: DocumentFormCatalogItem[]) {
  const codes: string[] = []
  const seen = new Set<string>()
  for (const item of items) {
    if (seen.has(item.module_code)) continue
    seen.add(item.module_code)
    codes.push(item.module_code)
  }
  return codes
}

function groupByModule(items: DocumentFormCatalogItem[]) {
  const groups: { code: string; items: DocumentFormCatalogItem[] }[] = []
  for (const item of items) {
    const current = groups.at(-1)
    if (current && current.code === item.module_code) {
      current.items.push(item)
      continue
    }
    groups.push({ code: item.module_code, items: [item] })
  }
  return groups
}

function editionLabel(edition: DocumentFormCatalogItem['edition']) {
  if (!edition) return '—'
  return `${edition.code} · ${edition.version}`
}

function moduleTitle(moduleCode: string) {
  const normalized = moduleCode.toUpperCase()
  return MODULE_DEFINITIONS.find((mod) => mod.code === normalized)?.title
}

function moduleFeaturePath(moduleCode: string) {
  const normalized = moduleCode.toUpperCase()
  const mod = MODULE_DEFINITIONS.find((m) => m.code === normalized)
  return mod ? ROUTES.feature(mod.slug) : null
}

export function DocumentFormsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const rawModuleCode = searchParams.get('module_code')?.trim() ?? ''
  const optionsQuery = useDocumentFormsCatalog()
  const listQuery = useDocumentFormsCatalog(rawModuleCode || undefined)

  const moduleCodes = uniqueModuleCodes(optionsQuery.data ?? listQuery.data ?? [])
  const selectedCode =
    moduleCodes.find((code) => code.toLowerCase() === rawModuleCode.toLowerCase()) ?? rawModuleCode
  const selectCodes =
    selectedCode && !moduleCodes.includes(selectedCode) ? [...moduleCodes, selectedCode] : moduleCodes

  function setModuleCode(next: string) {
    const params = new URLSearchParams(searchParams)
    if (next) params.set('module_code', next)
    else params.delete('module_code')
    setSearchParams(params)
  }

  return (
    <div className="mx-auto flex w-full max-w-5xl flex-col gap-6 px-4 py-16 md:px-8">
      <header className="flex flex-col gap-2">
        <p className="text-sm font-medium text-primary">Сервис</p>
        <h1 className="text-3xl font-semibold tracking-tight">Каталог форм</h1>
        <p className="max-w-2xl text-sm leading-relaxed text-muted-foreground">
          Опубликованные шаблоны документов: модуль, код формы, название, ключ хранения и редакция.
        </p>
      </header>

      {selectCodes.length > 0 ? (
        <div className="flex max-w-xs flex-col gap-2">
          <Label htmlFor="document-forms-module">Модуль</Label>
          <Select
            value={selectedCode || '__all__'}
            onValueChange={(next) => setModuleCode(next === '__all__' ? '' : next)}
          >
            <SelectTrigger id="document-forms-module" className="w-full">
              <SelectValue placeholder="Все модули" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="__all__">Все модули</SelectItem>
              {selectCodes.map((code) => (
                <SelectItem key={code} value={code}>
                  {code}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      ) : null}

      {listQuery.isLoading ? <ListSkeletonCard rows={6} /> : null}

      {listQuery.isError ? (
        <Alert variant="destructive">
          <AlertTitle>Каталог недоступен</AlertTitle>
          <AlertDescription>Не удалось загрузить формы. Обновите страницу чуть позже.</AlertDescription>
        </Alert>
      ) : null}

      {listQuery.data && listQuery.data.length === 0 ? (
        <EmptyStateCard
          title={rawModuleCode ? 'В выбранном модуле форм нет' : 'Каталог форм пуст'}
          description={
            rawModuleCode
              ? `По коду ${selectedCode} каталог ничего не вернул.`
              : 'Опубликованных форм пока нет. Список появится, когда шаблоны будут добавлены в каталог.'
          }
          action={
            rawModuleCode ? (
              <Button type="button" variant="outline" onClick={() => setModuleCode('')}>
                Показать все модули
              </Button>
            ) : undefined
          }
        />
      ) : null}

      {listQuery.data && listQuery.data.length > 0 ? (
        <div className="flex flex-col gap-8">
          {groupByModule(listQuery.data).map((group) => (
            <section key={group.code} className="flex flex-col gap-3">
              <div className="flex flex-wrap items-baseline gap-2">
                <h2 className="text-lg font-semibold tracking-tight">
                  {group.code}
                  {moduleTitle(group.code) ? ` — ${moduleTitle(group.code)}` : null}
                </h2>
                {moduleFeaturePath(group.code) ? (
                  <Link
                    to={moduleFeaturePath(group.code)!}
                    className="text-primary text-sm hover:underline"
                  >
                    Описание раздела
                  </Link>
                ) : null}
              </div>
              <Card className="shadow-elevated">
                <CardContent>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Название</TableHead>
                        <TableHead>Код формы</TableHead>
                        <TableHead>Ключ хранения</TableHead>
                        <TableHead>Редакция</TableHead>
                        <TableHead>Фильтр</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {group.items.map((row) => (
                        <TableRow key={row.id}>
                          <TableCell>{row.title}</TableCell>
                          <TableCell className="font-mono text-sm">{row.template_code}</TableCell>
                          <TableCell className="max-w-xs font-mono text-sm break-all">
                            {row.storage_key}
                          </TableCell>
                          <TableCell>{editionLabel(row.edition)}</TableCell>
                          <TableCell>
                            <Link
                              to={`${ROUTES.documentForms}?module_code=${encodeURIComponent(row.module_code)}`}
                              className="text-primary text-sm hover:underline"
                            >
                              Все формы модуля
                            </Link>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          ))}
        </div>
      ) : null}
    </div>
  )
}
