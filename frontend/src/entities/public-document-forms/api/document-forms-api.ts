import { apiRequest } from '@/shared/api/client'

export type DocumentFormEdition = {
  id: string
  code: string
  version: string
}

export type DocumentFormCatalogItem = {
  id: string
  module_code: string
  template_code: string
  title: string
  storage_key: string
  edition: DocumentFormEdition | null
}

export function fetchDocumentFormsCatalog(moduleCode?: string): Promise<DocumentFormCatalogItem[]> {
  const params = new URLSearchParams()
  if (moduleCode) {
    params.set('module_code', moduleCode)
  }
  const query = params.toString()
  const path = query ? `/public/document-forms?${query}` : '/public/document-forms'
  return apiRequest<DocumentFormCatalogItem[]>(path, { skipAuth: true })
}
