const rubFormatter = new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

/** Сумма в копейках → строка в рублях. */
export function formatKopecks(kopecks: number | null | undefined): string {
  if (kopecks == null || Number.isNaN(kopecks)) {
    return '—'
  }
  return rubFormatter.format(kopecks / 100)
}

const wholeRubFormatter = new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0,
})

/** Цена тарифа в рублях (витрина и кабинет), без копеек. */
export function formatRub(amount: number): string {
  return wholeRubFormatter.format(amount)
}

export function parseRubToKopecks(input: string): number | null {
  const normalized = input.replace(/\s/g, '').replace(',', '.')
  const value = Number.parseFloat(normalized)
  if (!Number.isFinite(value) || value < 0) {
    return null
  }
  return Math.round(value * 100)
}