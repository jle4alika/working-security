import { useMutation } from '@tanstack/react-query'

import { requestForgotPassword } from '@/entities/user'

export function useForgotPassword(email: string, onSent: () => void) {
  return useMutation({
    mutationFn: () => requestForgotPassword(email.trim()),
    onSuccess: () => onSent(),
  })
}
