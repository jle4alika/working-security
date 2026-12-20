import { useState } from 'react'

import { useCreateAudit } from '@/features/audit-inspection/hooks/use-audit-list'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

export function CreateAuditDialog({ orgId }: { orgId: string }) {
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('')
  const create = useCreateAudit(orgId)

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        setOpen(next)
        if (!next) setTitle('')
      }}
    >
      <DialogTrigger asChild>
        <Button type="button">Новая проверка</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новая проверка по чек-листу</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-3">
          <div className="flex flex-col gap-2">
            <Label htmlFor="audit-title">Название</Label>
            <Input
              id="audit-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Например: Еженедельный обход цеха"
            />
          </div>
        </div>
        <DialogFooter>
          <Button
            type="button"
            disabled={!title.trim() || create.isPending}
            onClick={() =>
              create.mutate(title, {
                onSuccess: () => setOpen(false),
              })
            }
          >
            Создать
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
