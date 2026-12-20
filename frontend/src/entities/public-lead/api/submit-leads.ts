import type {
  ConnectionLeadPayload,
  SpecialTariffLeadPayload,
} from '@/entities/public-lead/model/types'
import { apiRequest } from '@/shared/api/client'

export function submitConnectionLead(body: ConnectionLeadPayload): Promise<void> {
  return apiRequest<void>('/public/leads/connection', {
    method: 'POST',
    body,
    skipAuth: true,
  })
}

export function submitSpecialTariffLead(body: SpecialTariffLeadPayload): Promise<void> {
  return apiRequest<void>('/public/leads/special-tariff', {
    method: 'POST',
    body,
    skipAuth: true,
  })
}