import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { logoutJwt } from '@/entities/user'
import { clearAccessToken } from '@/shared/api/client'

export function useLogout() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: async () => {
      try {
        await logoutJwt()
      } finally {
        clearAccessToken()
      }
    },
    onSettled: () => {
      queryClient.clear()
      navigate(ROUTES.home, { replace: true })
    },
  })
}