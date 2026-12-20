import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from 'sonner'

import { addSfrTransfer } from '@/entities/sfr'
import { parseRubToKopecks } from '@/shared/lib/format-money'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ApiError } from '@/shared/api/client'

const SOURCE_MODULES = [
  { id: 'training', label: 'Обучение (М05)' },
  { id: 'medical', label: 'Медосмотры (М08)' },
  { id: 'ppe', label: 'СИЗ (М12)' },
]

type CostImportPanelProps = {
  orgId: string
  caseId: string
  onUpdated: () => void
}

export function CostImportPanel({ orgId, caseId, onUpdated }: CostImportPanelProps) {
  const [module, setModule] = useState('training')
  const [amountRub, setAmountRub] = useState('')
  const [note, setNote] = useState('')
  const queryClient = useQueryClient()

  const transferMutation = useMutation({
    mutationFn: () => {
      const kopecks = parseRubToKopecks(amountRub)
      if (kopecks == null || kopecks <= 0) throw new Error('Укажите сумму в рублях')
      return addSfrTransfer(orgId, caseId, {
        source_module: module,
        amount_kopecks: kopecks,
        note,
      })
    },
    onSuccess: (result) => {
      toast.success('Перенос добавлен')
      setAmountRub('')
      setNote('')
      if (result.calculation.limit_exceeded) {
        toast.warning(result.calculation.warning || 'Превышен лимит возмещения')
      }
      onUpdated()
      void queryClient.invalidateQueries({ queryKey: ['sfr', orgId, caseId] })
    },
    onError: (error) => toast.error(error instanceof ApiError ? error.message : 'Ошибка переноса'),
  })

  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted-foreground">
        Перенос фактических затрат из модулей обучения, медосмотров и СИЗ.
      </p>
      <div>
        <Label htmlFor="sfr-source-module">Источник</Label>
        <select
          id="sfr-source-module"
          className="border-input bg-background flex h-10 w-full rounded-lg border px-3 text-sm"
          value={module}
          onChange={(e) => setModule(e.target.value)}
        >
          {SOURCE_MODULES.map((item) => (
            <option key={item.id} value={item.id}>
              {item.label}
            </option>
          ))}
        </select>
      </div>
      <div>
        <Label htmlFor="sfr-amount">Сумма, ₽</Label>
        <Input
          id="sfr-amount"
          value={amountRub}
          onChange={(e) => setAmountRub(e.target.value)}
          placeholder="0,00"
        />
      </div>
      <div>
        <Label htmlFor="sfr-note">Комментарий</Label>
        <Input id="sfr-note" value={note} onChange={(e) => setNote(e.target.value)} />
      </div>
      <Button type="button" disabled={transferMutation.isPending} onClick={() => transferMutation.mutate()}>
        Добавить перенос
      </Button>
    </div>
  )
}