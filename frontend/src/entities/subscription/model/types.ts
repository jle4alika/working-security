export type SubscriptionMe = {
  status: string
  tariff_code: string | null
  pending_tariff_code: string | null
  billing_period: string | null
  period_end: string | null
  trial_ends_at: string | null
  trial_selected_module: string | null
  trial_active: boolean
}

export type TrialStartResponse = {
  trial_ends_at: string
  days: number
}

export type TrialSelectModuleBody = {
  module_code: string
}

export type CheckoutBody = {
  tariff_code: string
  billing_period?: string
  offer_accepted?: boolean
}

export type CheckoutResponse = {
  payment_id: string
  payment_url: string
  mock_complete_url?: string
}

/** Ответ `POST /subscription/activate-pending`: тариф уже переведён в active. */
export type ActivatePendingResponse = {
  tariff_code: string
  status: string
}

export type UpgradeBody = {
  tariff_code: string
}

/** Ответ `POST /subscription/upgrade`: смена тарифа вверх при активной подписке. */
export type UpgradeResponse = {
  tariff_code: string
  status: string
}