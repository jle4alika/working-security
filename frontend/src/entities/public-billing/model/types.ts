export type BillingPeriod = 'month' | 'year'

export type PublicTariff = {
  code: string
  name: string
  org_limit: number | null
  price: number
  monthly_equivalent: number
  includes_extended: boolean
  recommended: boolean
}

export type PublicBillingModuleMeta = {
  code: string
  group: string
  title: string
  extended: boolean
}

export type PublicFaqItem = {
  question: string
  answer_html: string
}

export type PublicBillingResponse = {
  period: BillingPeriod
  trial_days: number
  tariffs: PublicTariff[]
  modules: PublicBillingModuleMeta[]
  faq: PublicFaqItem[]
}