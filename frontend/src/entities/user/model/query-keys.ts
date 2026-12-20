/** Общий ключ сессии: и auth, и админка читают одного текущего пользователя. */
export const userQueryKeys = {
  session: ['auth', 'session'] as const,
}
