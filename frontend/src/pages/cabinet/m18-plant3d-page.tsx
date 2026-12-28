import { useEffect, useMemo, useState } from 'react'

import type { SubscriptionMe } from '@/entities/subscription'
import { Plant3dLayerLegend, Plant3dScene, usePlant3d } from '@/features/plant3d'
import { getModuleByCode } from '@/shared/config/modules'
import { ModuleCabinetShell } from '@/features/module-access/ui/module-cabinet-shell'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard, MotionTableRow } from '@/shared/ui/visual-states'

type Props = {
  orgId: string
  subscription?: SubscriptionMe
}

export function M18Plant3dPage({ orgId, subscription }: Props) {
  const [newSiteTitle, setNewSiteTitle] = useState('')
  const [selectedSiteId, setSelectedSiteId] = useState<string | null>(null)
  const [enabledLayers, setEnabledLayers] = useState<Record<string, boolean>>({})

  const {
    catalogQuery,
    sitesQuery,
    layersPreviewQuery,
    moduleForbidden,
    isLoading,
    createSite,
    wordMutation,
    excelMutation,
  } = usePlant3d({
    orgId,
    selectedSiteId,
    onSiteCreated: () => setNewSiteTitle(''),
  })

  useEffect(() => {
    if (!catalogQuery.data?.length) return
    setEnabledLayers((prev) => {
      const next = { ...prev }
      for (const layer of catalogQuery.data) {
        if (next[layer.code] === undefined) {
          next[layer.code] = true
        }
      }
      return next
    })
  }, [catalogQuery.data])

  useEffect(() => {
    const sites = sitesQuery.data
    if (!sites?.length) {
      setSelectedSiteId(null)
      return
    }
    if (!selectedSiteId || !sites.some((s) => s.id === selectedSiteId)) {
      setSelectedSiteId(sites[0].id)
    }
  }, [sitesQuery.data, selectedSiteId])

  const activeLayerCodes = useMemo(
    () => Object.entries(enabledLayers).filter(([, on]) => on).map(([code]) => code),
    [enabledLayers],
  )

  return (
    <ModuleCabinetShell
      code="M18"
      orgId={orgId}
      subscription={subscription}
      moduleForbidden={moduleForbidden}
      isLoading={isLoading}
    >
      <Card>
        <CardHeader>
          <CardTitle>Карта площадки</CardTitle>
          <CardDescription>
            Слои подгружаются из карточки площадки. Если у точки нет координат, она отображается на сетке
            схемы.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          {selectedSiteId && layersPreviewQuery.data ? (
            <>
              <Plant3dLayerLegend
                layers={(catalogQuery.data ?? []).map((l) => ({ code: l.code, title: l.title }))}
                enabledCodes={activeLayerCodes}
              />
              <Plant3dScene
                title={layersPreviewQuery.data.title}
                layers={layersPreviewQuery.data.layers}
                enabledLayerCodes={activeLayerCodes}
              />
            </>
          ) : (
            <EmptyStateCard
              title="Площадка не выбрана"
              description="Создайте площадку справа или выберите существующую, чтобы открыть трёхмерную карту слоёв."
            />
          )}
        </CardContent>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Каталог слоёв</CardTitle>
            <CardDescription>
              Активно слоёв: {activeLayerCodes.length} из {catalogQuery.data?.length ?? 0}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {(catalogQuery.data?.length ?? 0) === 0 ? (
              <EmptyStateCard title="Слоёв пока нет" description="Обновите страницу. Если слои не появятся, обратитесь к администратору организации." />
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Слой</TableHead>
                    <TableHead>Источник</TableHead>
                    <TableHead className="w-24 text-right">На карте</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {(catalogQuery.data ?? []).map((layer, index) => (
                    <MotionTableRow key={layer.code} index={index}>
                      <TableCell className="font-medium">{layer.title}</TableCell>
                      <TableCell>
                        <Badge variant="outline">
                          {getModuleByCode(layer.source_module)?.title ?? 'Связанный модуль'}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        <Checkbox
                          checked={enabledLayers[layer.code] ?? false}
                          onCheckedChange={(checked) =>
                            setEnabledLayers((prev) => ({
                              ...prev,
                              [layer.code]: checked === true,
                            }))
                          }
                          aria-label={`Слой ${layer.title}`}
                        />
                      </TableCell>
                    </MotionTableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Площадки</CardTitle>
            <CardDescription>Выберите площадку для предпросмотра точек по слоям.</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-3">
            <div className="flex gap-2">
              <Input
                placeholder="Название площадки"
                value={newSiteTitle}
                onChange={(e) => setNewSiteTitle(e.target.value)}
              />
              <Button
                type="button"
                disabled={!newSiteTitle.trim() || createSite.isPending}
                onClick={() => createSite.mutate(newSiteTitle.trim())}
              >
                Добавить
              </Button>
            </div>
            {(sitesQuery.data?.length ?? 0) === 0 ? (
              <EmptyStateCard title="Площадок пока нет" description="Создайте первую площадку для карты." />
            ) : (
              <ul className="flex flex-col gap-1">
                {(sitesQuery.data ?? []).map((site) => (
                  <li key={site.id} className="flex flex-wrap items-center gap-2">
                    <Button
                      type="button"
                      variant={selectedSiteId === site.id ? 'secondary' : 'ghost'}
                      className="h-auto min-w-0 flex-1 justify-start py-2"
                      onClick={() => setSelectedSiteId(site.id)}
                    >
                      {site.title}
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      disabled={wordMutation.isPending}
                      onClick={() => wordMutation.mutate(site.id)}
                    >
                      Документ
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      disabled={excelMutation.isPending}
                      onClick={() => excelMutation.mutate(site.id)}
                    >
                      Таблица
                    </Button>
                  </li>
                ))}
              </ul>
            )}
            <GeneratedFileNote />

            {selectedSiteId && layersPreviewQuery.data ? (
              <Card size="sm">
                <CardHeader>
                  <CardTitle>Точки по слоям</CardTitle>
                  <CardDescription>{layersPreviewQuery.data.title}</CardDescription>
                </CardHeader>
                <CardContent>
              <ul className="flex flex-col gap-1 text-sm">
                {activeLayerCodes.map((code) => {
                  const catalogEntry = catalogQuery.data?.find((l) => l.code === code)
                  const layers = layersPreviewQuery.data?.layers
                  const points =
                    layers && typeof layers === 'object' ? layers[code] : undefined
                  const count = Array.isArray(points) ? points.length : 0
                  return (
                    <li key={code} className="flex justify-between gap-2">
                      <span>{catalogEntry?.title ?? code}</span>
                      <span className="text-muted-foreground">{count} точек</span>
                    </li>
                  )
                })}
              </ul>
                </CardContent>
              </Card>
            ) : null}
          </CardContent>
        </Card>
      </div>
    </ModuleCabinetShell>
  )
}