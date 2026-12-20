import { apiRequest } from '@/shared/api/client'

export type DataRequestKind =
  | 'access'
  | 'rectification'
  | 'erasure'
  | 'withdraw_consent'
  | 'other'

export type PrivacyRequestBody = {
  kind: DataRequestKind
  email: string
  text?: string
}

export type PrivacyRequestResponse = {
  status: string
  kind: string
  id: string
  sla_due_at: string | null
}

export function createPrivacyRequest(body: PrivacyRequestBody): Promise<PrivacyRequestResponse> {
  return apiRequest<PrivacyRequestResponse>('/privacy/requests', {
    method: 'POST',
    body: { ...body, text: body.text ?? '' },
  })
}

export function patchPrivacyConsents(mailingOptIn: boolean): Promise<{
  user_id: string
  mailing_opt_in: boolean
}> {
  const params = new URLSearchParams()
  params.set('mailing_opt_in', String(mailingOptIn))
  return apiRequest(`/privacy/me/consents?${params.toString()}`, {
    method: 'PATCH',
  })
}