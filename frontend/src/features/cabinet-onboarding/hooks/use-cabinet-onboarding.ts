import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import {
  createOrganization,
  orgQueryKeys,
  patchOrganization,
  setActiveOrganization,
  type OrganizationDetails,
} from '@/entities/organization'
import { selectTrialModule, startTrial, subscriptionQueryKeys } from '@/entities/subscription'
import { ApiError } from '@/shared/api/client'
import type { ModuleCode } from '@/shared/config/modules'
import { MODULE_DEFINITIONS } from '@/shared/config/modules'
import { ROUTES } from '@/shared/config/routes'

const TRIAL_ALWAYS = new Set(['M05', 'M15'])
const TRIAL_EXCLUDED = new Set(['M18', 'M19', 'M20', 'M21'])

export const trialSelectableModules = MODULE_DEFINITIONS.filter(
  (module) => !TRIAL_ALWAYS.has(module.code) && !TRIAL_EXCLUDED.has(module.code),
)

type Step = 1 | 2 | 3

export function useCabinetOnboarding() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [step, setStep] = useState<Step>(1)
  const [moduleCode, setModuleCode] = useState<ModuleCode | ''>('')
  const [orgName, setOrgName] = useState('')
  const [orgInn, setOrgInn] = useState('')
  const [orgDirector, setOrgDirector] = useState('')
  const [error, setError] = useState<string | null>(null)

  const runStep = useMutation({
    mutationFn: async () => {
      setError(null)
      if (step === 1) {
        await startTrial()
        return
      }
      if (step === 2) {
        if (!moduleCode) throw new ApiError(400, 'Выберите модуль')
        await selectTrialModule({ module_code: moduleCode })
        return
      }
      if (!orgName.trim()) throw new ApiError(400, 'Укажите название организации')
      const org = await createOrganization(orgName.trim())
      const details: OrganizationDetails = {}
      const inn = orgInn.trim()
      const director = orgDirector.trim()
      if (inn) details.inn = inn
      if (director) details.director_full_name = director
      if (Object.keys(details).length > 0) {
        await patchOrganization(org.id, { details })
      }
      await setActiveOrganization(org.id)
      await queryClient.invalidateQueries({ queryKey: orgQueryKeys.list })
      navigate(ROUTES.cabinet(org.id), { replace: true })
    },
    onSuccess: () => {
      if (step === 1) {
        void queryClient.invalidateQueries({ queryKey: subscriptionQueryKeys.me })
        setStep(2)
      } else if (step === 2) {
        setStep(3)
      }
    },
    onError: (err) => {
      setError(err instanceof ApiError ? err.message : 'Не удалось выполнить шаг')
    },
  })

  return {
    step,
    moduleCode,
    setModuleCode,
    orgName,
    setOrgName,
    orgInn,
    setOrgInn,
    orgDirector,
    setOrgDirector,
    error,
    pending: runStep.isPending,
    submit: () => runStep.mutate(),
    selectableModules: trialSelectableModules,
  }
}
