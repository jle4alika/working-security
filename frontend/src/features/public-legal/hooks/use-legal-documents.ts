import { useQuery } from '@tanstack/react-query'

import { fetchLegalDocuments } from '@/entities/public-legal'

export function useLegalDocuments() {
  return useQuery({
    queryKey: ['public', 'legal-documents'],
    queryFn: fetchLegalDocuments,
  })
}
