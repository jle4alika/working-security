export type PlantScenePoint = {
  sourceId: string
  title: string
  status: string
  layerCode: string
  x: number
  y: number
  z: number
  value: number | null
}

const LAYER_COLORS: Record<string, number> = {
  sout: 0x2563eb,
  risks: 0xea580c,
  incidents: 0xdc2626,
  headcount: 0x16a34a,
  equipment: 0x7c3aed,
}

export function layerColor(layerCode: string): number {
  return LAYER_COLORS[layerCode] ?? 0x64748b
}

/** CSS-цвет столбика на сцене (для легенды в UI). */
export function layerColorCss(layerCode: string): string {
  const hex = layerColor(layerCode)
  return `#${hex.toString(16).padStart(6, '0')}`
}

function asNumber(value: unknown): number | null {
  if (typeof value === 'number' && Number.isFinite(value)) return value
  if (typeof value === 'string' && value.trim() !== '') {
    const parsed = Number(value)
    return Number.isFinite(parsed) ? parsed : null
  }
  return null
}

function readGeometry(raw: unknown): { x: number | null; y: number | null; z: number | null } {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    return { x: null, y: null, z: null }
  }
  const geom = raw as Record<string, unknown>
  return {
    x: asNumber(geom.x ?? geom.lon ?? geom.lng),
    y: asNumber(geom.y ?? geom.z ?? geom.height),
    z: asNumber(geom.z ?? geom.lat ?? geom.y),
  }
}

function fallbackPosition(index: number, layerIndex: number): { x: number; y: number; z: number } {
  const col = index % 6
  const row = Math.floor(index / 6)
  return {
    x: (col - 2.5) * 2.2,
    y: 0.45 + layerIndex * 0.15,
    z: (row - 1) * 2.2 + layerIndex * 0.4,
  }
}

export function collectScenePoints(
  layers: Record<string, unknown[]> | undefined,
  enabledCodes: string[],
): PlantScenePoint[] {
  if (!layers) return []
  const points: PlantScenePoint[] = []
  enabledCodes.forEach((layerCode, layerIndex) => {
    const rawPoints = layers[layerCode]
    if (!Array.isArray(rawPoints)) return
    rawPoints.forEach((raw, index) => {
      if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return
      const row = raw as Record<string, unknown>
      const geom = readGeometry(row.geometry)
      const fallback = fallbackPosition(index, layerIndex)
      const value = asNumber(row.layer_value)
      points.push({
        sourceId: typeof row.source_id === 'string' ? row.source_id : `${layerCode}-${index}`,
        title: typeof row.title === 'string' && row.title.trim() ? row.title : 'Точка слоя',
        status: typeof row.status === 'string' ? row.status : '',
        layerCode,
        x: geom.x ?? fallback.x,
        y: geom.y ?? fallback.y + (value != null ? Math.min(Math.max(value, 0), 10) * 0.08 : 0),
        z: geom.z ?? fallback.z,
        value,
      })
    })
  })
  return points
}
