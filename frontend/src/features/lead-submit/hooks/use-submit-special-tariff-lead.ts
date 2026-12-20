import { useMutation } from '@tanstack/react-query'

import { submitSpecialTariffLead, type SpecialTariffLeadPayload } from '@/entities/public-lead'

export function useSubmitSpecialTariffLead() {
  return useMutation({
    mutationFn: (payload: SpecialTariffLeadPayload) => submitSpecialTariffLead(payload),
  })
}