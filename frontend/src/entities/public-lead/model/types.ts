export type ConnectionLeadPayload = {
  contact_email: string
  tariff_preset?: string | null
  organization_name?: string
  comment?: string
  contact_phone?: string
  contact_method?: string
  convenient_time?: string
  org_count?: number | null
  policy_ack?: boolean
  captcha_token?: string
}

export type SpecialTariffLeadPayload = {
  contact_email: string
  contact_phone?: string
  basis_type: string
  basis_reference?: string
  comment?: string
  policy_ack?: boolean
  captcha_token?: string
}