export type BearerResponse = {
  access_token: string
  token_type: string
}

export type UserRead = {
  id: string
  email: string
  is_active: boolean
  is_superuser: boolean
  is_verified: boolean
}

export type ConsentEntry = {
  consent_type: string
  document_version_id?: string | null
}

export type RegisterBody = {
  email: string
  password: string
  username: string
  full_name: string
  job_title?: string
  birth_day?: number | null
  birth_month?: number | null
  consents?: ConsentEntry[]
  captcha_token?: string
}