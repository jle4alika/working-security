import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { getAccessToken } from '@/shared/api/client'

export function RequireAuth() {
  const location = useLocation()
  const token = getAccessToken()

  if (!token) {
    return <Navigate to={ROUTES.authLogin} state={{ from: location.pathname }} replace />
  }

  return <Outlet />
}