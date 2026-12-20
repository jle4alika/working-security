import { useMutation } from '@tanstack/react-query'

import { submitConnectionLead, type ConnectionLeadPayload } from '@/entities/public-lead'

export function useSubmitConnectionLead() {
  return useMutation({
    mutationFn: (payload: ConnectionLeadPayload) => submitConnectionLead(payload),
  })
}