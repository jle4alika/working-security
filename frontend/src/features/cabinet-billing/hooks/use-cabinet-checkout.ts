import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'

import type { BillingPeriod } from '@/entities/public-billing'
import {
  activatePendingSubscription,
  checkoutSubscription,
  mockCompletePayment,
  subscriptionQueryKeys,
  upgradeSubscription,
} from '@/entities/subscription'
import { ApiError } from '@/shared/api/client'

export function useCabinetCheckout(period: BillingPeriod, offerAccepted: boolean) {
  const queryClient = useQueryClient()
  const [paymentId, setPaymentId] = useState<string | null>(null)
  const [checkoutError, setCheckoutError] = useState<string | null>(null)
  const [actionMessage, setActionMessage] = useState<string | null>(null)

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: subscriptionQueryKeys.me })
  }

  const checkout = useMutation({
    mutationFn: (tariffCode: string) => {
      if (!offerAccepted) {
        throw new ApiError(400, 'Необходимо принять оферту')
      }
      return checkoutSubscription({
        tariff_code: tariffCode,
        billing_period: period,
        offer_accepted: true,
      })
    },
    onSuccess: (result) => {
      setPaymentId(result.payment_id)
      setActionMessage(
        result.mock_complete_url
          ? 'Платёж создан. Подтвердите его кнопкой ниже: банковская оплата на этом стенде не подключена.'
          : 'Платёж создан. Перейдите по ссылке оплаты. Когда банк подтвердит платёж, активируйте тариф.',
      )
      setCheckoutError(null)
      invalidate()
    },
    onError: (err) => {
      setCheckoutError(err instanceof ApiError ? err.message : 'Не удалось создать платёж')
    },
  })

  const mockComplete = useMutation({
    mutationFn: () => {
      const id = paymentId ?? checkout.data?.payment_id
      if (!id) throw new ApiError(400, 'Нет идентификатора платежа')
      return mockCompletePayment(id)
    },
    onSuccess: () => {
      setActionMessage('Оплата на стенде подтверждена. Если тариф ещё не активен, активируйте его.')
      invalidate()
    },
    onError: (err) => {
      setCheckoutError(err instanceof ApiError ? err.message : 'Ошибка mock-оплаты')
    },
  })

  const activate = useMutation({
    mutationFn: () => activatePendingSubscription(),
    onSuccess: (result) => {
      const code = result.tariff_code?.trim()
      setActionMessage(
        result.status === 'active'
          ? code
            ? `Тариф ${code} активирован.`
            : 'Тариф активирован.'
          : 'Сервер принял запрос. Обновите состояние подписки, если тариф не сменился.',
      )
      invalidate()
    },
    onError: (err) => {
      setCheckoutError(err instanceof ApiError ? err.message : 'Не удалось активировать')
    },
  })

  const upgrade = useMutation({
    mutationFn: (tariffCode: string) => upgradeSubscription({ tariff_code: tariffCode }),
    onSuccess: (result) => {
      const code = result.tariff_code?.trim()
      setActionMessage(code ? `Тариф повышен до ${code}.` : 'Тариф повышен.')
      setCheckoutError(null)
      invalidate()
    },
    onError: (err) => {
      setCheckoutError(err instanceof ApiError ? err.message : 'Не удалось повысить тариф')
    },
  })

  return {
    paymentId: paymentId ?? checkout.data?.payment_id ?? null,
    paymentUrl: checkout.data?.payment_url ?? null,
    mockCompleteUrl: checkout.data?.mock_complete_url ?? null,
    checkoutError,
    actionMessage,
    checkout,
    mockComplete,
    activate,
    upgrade,
  }
}
