import { useMutation, useQuery } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  createPrivacyRequest,
  patchPrivacyConsents,
  type DataRequestKind,
} from '@/entities/privacy'
import { fetchCurrentUser, userQueryKeys } from '@/entities/user'
import { ApiError } from '@/shared/api/client'

type UsePrivacyProfileArgs = {
  kind: DataRequestKind
  email: string
  text: string
  onMailingSaved: (value: boolean) => void
}

export function usePrivacyProfile({ kind, email, text, onMailingSaved }: UsePrivacyProfileArgs) {
  const userQuery = useQuery({
    queryKey: userQueryKeys.session,
    queryFn: fetchCurrentUser,
  })

  const submitRequest = useMutation({
    mutationFn: () =>
      createPrivacyRequest({
        kind,
        email: email.trim(),
        text: text.trim(),
      }),
    onSuccess: (result) => {
      toast.success('Обращение принято')
      if (result.sla_due_at) {
        toast.message(
          `Ответ оператора ожидается до ${new Date(result.sla_due_at).toLocaleDateString('ru-RU')}`,
        )
      }
    },
    onError: (error) => {
      toast.error(error instanceof ApiError ? error.message : 'Не удалось отправить обращение')
    },
  })

  const patchMailing = useMutation({
    mutationFn: (value: boolean) => patchPrivacyConsents(value),
    onSuccess: (_data, value) => {
      onMailingSaved(value)
      toast.success(value ? 'Рассылка включена' : 'Рассылка отключена')
    },
    onError: (error) => {
      toast.error(error instanceof ApiError ? error.message : 'Не удалось сохранить согласие')
    },
  })

  return { userQuery, submitRequest, patchMailing }
}
