import { layerColorCss } from '@/features/plant3d/lib/layer-points'

type LayerRow = { code: string; title: string }

type Props = {
  layers: LayerRow[]
  enabledCodes: string[]
}

/** Легенда цветов слоёв на 3D-сцене (read-model, без редактора зон). */
export function Plant3dLayerLegend({ layers, enabledCodes }: Props) {
  const enabled = new Set(enabledCodes)
  const visible = layers.filter((layer) => enabled.has(layer.code))

  if (visible.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        Включите хотя бы один слой в каталоге, чтобы увидеть цвета на карте.
      </p>
    )
  }

  return (
    <ul className="flex flex-wrap gap-3 text-sm" aria-label="Легенда слоёв карты">
      {visible.map((layer) => (
        <li key={layer.code} className="flex items-center gap-2">
          <span
            className="inline-block size-3 shrink-0 rounded-sm border border-border"
            style={{ backgroundColor: layerColorCss(layer.code) }}
            aria-hidden
          />
          <span>{layer.title}</span>
        </li>
      ))}
    </ul>
  )
}