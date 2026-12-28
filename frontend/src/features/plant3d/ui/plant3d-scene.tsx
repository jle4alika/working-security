import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

import {
  collectScenePoints,
  layerColor,
  type PlantScenePoint,
} from '@/features/plant3d/lib/layer-points'
import { Button } from '@/shared/ui/button'
import { EmptyStateCard } from '@/shared/ui/visual-states'

type CameraMode = 'isometric' | 'topDown'

type Props = {
  title: string
  layers: Record<string, unknown[]> | undefined
  enabledLayerCodes: string[]
}

function applyCameraMode(camera: THREE.PerspectiveCamera, mode: CameraMode) {
  if (mode === 'topDown') {
    camera.position.set(0, 22, 0.01)
  } else {
    camera.position.set(12, 10, 12)
  }
  camera.lookAt(0, 0, 0)
}

function buildPointMesh(point: PlantScenePoint): THREE.Mesh {
  const height = 0.7 + (point.value != null ? Math.min(Math.max(point.value, 0), 8) * 0.12 : 0)
  const geometry = new THREE.BoxGeometry(0.9, height, 0.9)
  const material = new THREE.MeshStandardMaterial({
    color: layerColor(point.layerCode),
    metalness: 0.1,
    roughness: 0.55,
  })
  const mesh = new THREE.Mesh(geometry, material)
  mesh.position.set(point.x, height / 2, point.z)
  mesh.userData = { title: point.title, layerCode: point.layerCode }
  return mesh
}

export function Plant3dScene({ title, layers, enabledLayerCodes }: Props) {
  const hostRef = useRef<HTMLDivElement | null>(null)
  const [mode, setMode] = useState<CameraMode>('isometric')
  const [webglError, setWebglError] = useState<string | null>(null)
  const points = collectScenePoints(layers, enabledLayerCodes)
  const layerKey = enabledLayerCodes.join('|')

  useEffect(() => {
    const host = hostRef.current
    if (!host) return
    if (points.length === 0) return

    const width = host.clientWidth || 640
    const height = host.clientHeight || 360
    const scene = new THREE.Scene()
    scene.background = new THREE.Color(0xf4f7fb)

    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 200)
    applyCameraMode(camera, mode)

    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true })
      setWebglError(null)
    } catch {
      setWebglError('Браузер не смог открыть WebGL. Список точек ниже остаётся доступен.')
      return
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setSize(width, height)
    host.replaceChildren(renderer.domElement)

    const controls = new OrbitControls(camera, renderer.domElement)
    controls.enableDamping = true
    controls.target.set(0, 0, 0)

    scene.add(new THREE.AmbientLight(0xffffff, 0.75))
    const sun = new THREE.DirectionalLight(0xffffff, 0.85)
    sun.position.set(8, 16, 6)
    scene.add(sun)

    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(28, 28),
      new THREE.MeshStandardMaterial({ color: 0xdbe4f0, roughness: 0.9 }),
    )
    ground.rotation.x = -Math.PI / 2
    scene.add(ground)
    const grid = new THREE.GridHelper(28, 14, 0x94a3b8, 0xcbd5e1)
    scene.add(grid)

    const scenePoints = collectScenePoints(layers, enabledLayerCodes)
    const meshes = scenePoints.map((point) => {
      const mesh = buildPointMesh(point)
      scene.add(mesh)
      return mesh
    })

    let frame = 0
    const tick = () => {
      controls.update()
      renderer.render(scene, camera)
      frame = window.requestAnimationFrame(tick)
    }
    tick()

    const resize = () => {
      const nextWidth = host.clientWidth || 640
      const nextHeight = host.clientHeight || 360
      camera.aspect = nextWidth / nextHeight
      camera.updateProjectionMatrix()
      renderer.setSize(nextWidth, nextHeight)
    }
    const observer = new ResizeObserver(resize)
    observer.observe(host)

    return () => {
      window.cancelAnimationFrame(frame)
      observer.disconnect()
      controls.dispose()
      meshes.forEach((mesh) => {
        mesh.geometry.dispose()
        const material = mesh.material
        if (Array.isArray(material)) material.forEach((item) => item.dispose())
        else material.dispose()
      })
      ground.geometry.dispose()
      const groundMaterial = ground.material
      if (!Array.isArray(groundMaterial)) groundMaterial.dispose()
      grid.geometry.dispose()
      const gridMaterial = grid.material
      if (Array.isArray(gridMaterial)) gridMaterial.forEach((item) => item.dispose())
      else gridMaterial.dispose()
      renderer.dispose()
      host.replaceChildren()
    }
  }, [enabledLayerCodes, layerKey, layers, mode])

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm text-muted-foreground">
          {title}: точек на сцене {points.length}. Цвет столбика — слой, высота — числовое значение слоя, если
          оно указано в данных.
        </p>
        <div className="flex gap-2">
          <Button
            type="button"
            size="sm"
            variant={mode === 'isometric' ? 'secondary' : 'outline'}
            onClick={() => setMode('isometric')}
          >
            Изометрия
          </Button>
          <Button
            type="button"
            size="sm"
            variant={mode === 'topDown' ? 'secondary' : 'outline'}
            onClick={() => setMode('topDown')}
          >
            Сверху
          </Button>
        </div>
      </div>
      {webglError ? <p className="text-sm text-destructive">{webglError}</p> : null}
      {points.length === 0 && !webglError ? (
        <EmptyStateCard
          title="Точек на карте нет"
          description="Для выбранной площадки и включённых слоёв координаты не загрузились. Проверьте список «Точки по слоям» ниже или включите другие слои."
        />
      ) : null}
      <div
        ref={hostRef}
        className={`h-[360px] w-full overflow-hidden rounded-lg border bg-muted ${points.length === 0 ? 'hidden' : ''}`}
        role="img"
        aria-label={`Трёхмерная карта площадки ${title}`}
      />
    </div>
  )
}
