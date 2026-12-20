import type {
  ActivatePendingResponse,
  CheckoutBody,
  CheckoutResponse,
  SubscriptionMe,
  TrialSelectModuleBody,
  TrialStartResponse,
  UpgradeBody,
  UpgradeResponse,
} from '@/entities/subscription/model/types'
import { apiRequest } from '@/shared/api/client'

export function fetchSubscriptionMe(): Promise<SubscriptionMe> {
  return apiRequest<SubscriptionMe>('/subscription/me')
}

export function startTrial(): Promise<TrialStartResponse> {
  return apiRequest<TrialStartResponse>('/subscription/trial/start', { method: 'POST' })
}

export function selectTrialModule(body: TrialSelectModuleBody): Promise<{ selected_module_code: string }> {
  return apiRequest<{ selected_module_code: string }>('/subscription/trial/select-module', {
    method: 'POST',
    body,
  })
}

export function checkoutSubscription(body: CheckoutBody): Promise<CheckoutResponse> {
  return apiRequest<CheckoutResponse>('/subscription/checkout', {
    method: 'POST',
    body: {
      billing_period: 'month',
      ...body,
      offer_accepted: body.offer_accepted === true,
    },
  })
}

export function activatePendingSubscription(): Promise<ActivatePendingResponse> {
  return apiRequest<ActivatePendingResponse>('/subscription/activate-pending', { method: 'POST' })
}

export function upgradeSubscription(body: UpgradeBody): Promise<UpgradeResponse> {
  return apiRequest<UpgradeResponse>('/subscription/upgrade', {
    method: 'POST',
    body,
  })
}

export function mockCompletePayment(paymentId: string): Promise<Record<string, unknown>> {
  return apiRequest<Record<string, unknown>>(`/billing/mock/complete/${encodeURIComponent(paymentId)}`, {
    method: 'POST',
  })
}