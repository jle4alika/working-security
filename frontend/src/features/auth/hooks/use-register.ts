import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'

import { loginWithPassword, registerUser, type ConsentEntry } from '@/entities/user'
import { ROUTES } from '@/shared/config/routes'

const USERNAME_RE = /^[a-zA-Z0-9_]{3,32}$/

function normalizeLoginName(email: string, username: string): string {
  const trimmed = username.trim()
  if (USERNAME_RE.test(trimmed)) return trimmed
  const source = trimmed || email.split('@')[0] || 'user'
  let sanitized = source.replace(/[^a-zA-Z0-9_]+/g, '_').replace(/^_+|_+$/g, '')
  if (sanitized.length < 3) {
    const local = (email.split('@')[0] || '').replace(/[^a-zA-Z0-9_]+/g, '_').replace(/^_+|_+$/g, '')
    sanitized = sanitized ? `${sanitized}_${local}`.replace(/^_+|_+$/g, '') : local
  }
  if (sanitized.length < 3) sanitized = `${sanitized || 'u'}_usr`
  return sanitized.slice(0, 32)
}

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
      const loginName = normalizeLoginName(email.trim(), username)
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
