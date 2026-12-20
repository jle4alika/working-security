import type { BearerResponse, RegisterBody, UserRead } from '@/entities/user/model/types'
import { apiRequest, setAccessToken } from '@/shared/api/client'

export async function loginWithPassword(username: string, password: string): Promise<BearerResponse> {
  const form = new URLSearchParams()
  form.set('username', username)
  form.set('password', password)
  const result = await apiRequest<BearerResponse>('/auth/jwt/login', {
    method: 'POST',
    body: form.toString(),
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    skipAuth: true,
  })
  if (typeof result?.access_token !== 'string' || result.access_token.length === 0) {
    throw new Error('Сервер не вернул ключ входа. Повторите попытку.')
  }
  setAccessToken(result.access_token)
  return result
}

export function registerUser(body: RegisterBody): Promise<UserRead> {
  return apiRequest<UserRead>('/auth/register', {
    method: 'POST',
    body,
    skipAuth: true,
  })
}

export function requestForgotPassword(email: string): Promise<void> {
  return apiRequest<void>('/auth/forgot-password', {
    method: 'POST',
    body: { email },
    skipAuth: true,
  })
}

export function logoutJwt(): Promise<void> {
  return apiRequest<void>('/auth/jwt/logout', { method: 'POST' })
}

export function fetchCurrentUser(): Promise<UserRead> {
  return apiRequest<UserRead>('/users/me')
}