import { apiRequest } from '@/shared/api/client'

export type LegalDocumentVersion = {
  id: string
  slug: string
  version: string
  url: string
}

export function fetchLegalDocuments(): Promise<LegalDocumentVersion[]> {
  return apiRequest<LegalDocumentVersion[]>('/public/legal-documents', { skipAuth: true })
}