#!/usr/bin/env node
/**
 * Проверка границ Feature-Sliced Design без eslint-plugin-boundaries.
 * Запуск: npm run lint:fsd
 *
 * Ошибки (код 1): импорт вверх, кросс-импорт слайсов одного слоя,
 * обход index.ts снаружи слайса.
 * Предупреждения: pages → src/modules (временный слой, см. docs/frontend/fsd-arhitektura.md).
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const srcRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../src')
const RANK = {
  shared: 1,
  entities: 2,
  features: 3,
  widgets: 4,
  pages: 5,
  modules: 5,
  app: 6,
}
const SLICED = new Set(['pages', 'widgets', 'features', 'entities'])

function walk(dir, acc = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) walk(full, acc)
    else if (/\.tsx?$/.test(entry.name) && !entry.name.endsWith('.d.ts')) acc.push(full)
  }
  return acc
}

function toPosix(filePath) {
  return path.relative(srcRoot, filePath).split(path.sep).join('/')
}

function layerOf(rel) {
  const name = rel.split('/')[0]
  return Object.hasOwn(RANK, name) ? name : null
}

function sliceOf(rel) {
  const parts = rel.split('/')
  if (!SLICED.has(parts[0])) return null
  return parts[1] ?? null
}

function resolveSpecifier(fromFile, spec) {
  if (spec.startsWith('@/')) return spec.slice(2)
  if (!spec.startsWith('.')) return null
  const abs = path.resolve(path.dirname(fromFile), spec)
  const rel = path.relative(srcRoot, abs)
  if (rel.startsWith('..') || path.isAbsolute(rel)) return null
  return rel.split(path.sep).join('/').replace(/\.(tsx?|jsx?)$/, '')
}

function indexExists(layer, slice) {
  return fs.existsSync(path.join(srcRoot, layer, slice, 'index.ts'))
}

const errors = []
const warnings = []

for (const file of walk(srcRoot)) {
  const rel = toPosix(file)
  const importerLayer = layerOf(rel)
  if (!importerLayer) continue
  const lines = fs.readFileSync(file, 'utf8').split('\n')
  lines.forEach((line, index) => {
    const stripped = line.replace(/\/\*.*\*\//g, '')
    if (stripped.trimStart().startsWith('//')) return
    const specs = []
    for (const match of stripped.matchAll(/from\s+['"]([^'"]+)['"]/g)) specs.push(match[1])
    for (const match of stripped.matchAll(/import\s+['"]([^'"]+)['"]/g)) specs.push(match[1])
    for (const spec of specs) {
      const target = resolveSpecifier(file, spec)
      if (!target) continue
      const targetLayer = layerOf(target)
      if (!targetLayer) continue
      const at = `${rel}:${index + 1}`

      if (RANK[importerLayer] < RANK[targetLayer]) {
        errors.push(`${at} импорт вверх: ${importerLayer} → ${targetLayer} (${spec})`)
        continue
      }

      if (importerLayer === 'pages' && targetLayer === 'modules') {
        warnings.push(`${at} временный слой modules (${spec})`)
      }
      if (importerLayer === 'modules' && targetLayer === 'pages') {
        errors.push(`${at} modules не импортирует pages (${spec})`)
      }

      if (SLICED.has(importerLayer) && importerLayer === targetLayer) {
        const fromSlice = sliceOf(rel)
        const toSlice = sliceOf(target)
        if (fromSlice && toSlice && fromSlice !== toSlice) {
          errors.push(`${at} кросс-слайс ${importerLayer}/${fromSlice} → ${toSlice} (${spec})`)
        }
      }

      if (SLICED.has(targetLayer)) {
        const toSlice = sliceOf(target)
        const parts = target.split('/')
        const sameSlice = importerLayer === targetLayer && sliceOf(rel) === toSlice
        if (!sameSlice && toSlice && parts.length > 2 && indexExists(targetLayer, toSlice)) {
          errors.push(
            `${at} обход публичного API: импортируйте @/${targetLayer}/${toSlice}, не ${spec}`,
          )
        }
      }
    }
  })
}

if (warnings.length > 0) {
  console.log(`FSD warnings (${warnings.length}), слой src/modules ещё не разобран:`)
  for (const warning of warnings) console.log(`  ${warning}`)
}

if (errors.length > 0) {
  console.error(`FSD errors (${errors.length}):`)
  for (const error of errors) console.error(`  ${error}`)
  process.exit(1)
}

console.log(`FSD boundaries: ok (${warnings.length} предупреждений по src/modules)`)
