import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'

import { loginWithPassword, registerUser, type ConsentEntry } from '@/entities/user'
import { ROUTES } from '@/shared/config/routes'

type UseRegisterArgs = {
  email: string
  password: string
  fullName: string
  jobTitle: string
  username: string
  policyOk: boolean
  offerOk: boolean
}

export function useRegister({
  email,
  password,
  fullName,
  jobTitle,
  username,
  policyOk,
  offerOk,
}: UseRegisterArgs) {
  const navigate = useNavigate()

  return useMutation({
    mutationFn: async () => {
      const consents: ConsentEntry[] = []
      if (policyOk) consents.push({ consent_type: 'policy' })
      if (offerOk) consents.push({ consent_type: 'offer' })
      const loginName =
        username.trim() ||
        email
          .split('@')[0]
          ?.replace(/[^a-zA-Z0-9_]/g, '_')
          .slice(0, 32) ||
        'user'
      await registerUser({
        email: email.trim(),
        password,
        username: loginName,
        full_name: fullName.trim(),
        job_title: jobTitle.trim(),
        consents,
      })
      await loginWithPassword(email.trim(), password)
    },
    onSuccess: () => {
      navigate(ROUTES.cabinetStart, { replace: true })
    },
  })
}
