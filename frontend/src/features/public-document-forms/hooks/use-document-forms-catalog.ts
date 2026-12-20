import { useQuery } from '@tanstack/react-query'

import { fetchDocumentFormsCatalog } from '@/entities/public-document-forms'

export function useDocumentFormsCatalog(moduleCode?: string) {
  const code = moduleCode?.trim() || undefined

  return useQuery({
    queryKey: ['public', 'document-forms', code ?? null],
    queryFn: () => fetchDocumentFormsCatalog(code),
  })
}
