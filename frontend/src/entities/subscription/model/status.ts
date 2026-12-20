export function subscriptionStatusLabel(status: string, trialActive: boolean): string {
  if (status === 'trial' && trialActive) return 'Пробный период'
  if (status === 'active') return 'Активна'
  if (status === 'pending_activation') return 'Ожидает активации'
  if (status === 'expired') return 'Истекла'
  return status === 'none' ? 'Нет подписки' : status
}

export function isSubscriptionBlocked(status: string, trialActive: boolean): boolean {
  return status === 'expired' || (status === 'trial' && !trialActive) || status === 'none'
}
