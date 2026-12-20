import { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import { onSessionExpired } from '@/shared/api/client'
import { ROUTES } from '@/shared/config/routes'

/** 401 на защищённом запросе очищает токен и возвращает на вход. */
export function SessionExpiredRedirect() {
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    return onSessionExpired(() => {
      if (location.pathname.startsWith('/auth/')) return
      navigate(ROUTES.authLogin, { replace: true, state: { from: location.pathname } })
    })
  }, [location.pathname, navigate])

  return null
}
