import { useMutation } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'

import { loginWithPassword } from '@/entities/user'

type UseLoginArgs = {
  email: string
  password: string
  from: string
}

export function useLogin({ email, password, from }: UseLoginArgs) {
  const navigate = useNavigate()

  return useMutation({
    mutationFn: () => loginWithPassword(email.trim(), password),
    onSuccess: () => {
      navigate(from, { replace: true })
    },
  })
}
