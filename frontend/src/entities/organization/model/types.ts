export type OrganizationDetails = {
  schema_version?: string | null
  inn?: string | null
  kpp?: string | null
  ogrn?: string | null
  legal_address?: string | null
  actual_address?: string | null
  phone?: string | null
  email?: string | null
  director_full_name?: string | null
  director_position?: string | null
  bank_name?: string | null
  bank_bik?: string | null
  checking_account?: string | null
  correspondent_account?: string | null
}

export type Organization = {
  id: string
  name: string
  status: string
  details: OrganizationDetails
}

export type ActiveOrgResponse = {
  organization_id: string | null
}