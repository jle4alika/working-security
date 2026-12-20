import { type OtPlanItem, planSourceTypeLabel } from '@/entities/ot-plan'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from '@/shared/ui/sheet'

type SourceTraceDrawerProps = {
  item: OtPlanItem | null
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function SourceTraceDrawer({ item, open, onOpenChange }: SourceTraceDrawerProps) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent>
        <SheetHeader>
          <SheetTitle>Источник пункта</SheetTitle>
          <SheetDescription>Связь с модулем-источником</SheetDescription>
        </SheetHeader>
        {item ? (
          <dl className="mt-4 flex flex-col gap-2 text-sm">
            <div>
              <dt className="text-muted-foreground">Пункт</dt>
              <dd>{item.title}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Тип источника</dt>
              <dd>{planSourceTypeLabel(item.source_type)}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Где смотреть исходную запись</dt>
              <dd>
                {item.source_id
                  ? 'Откройте модуль-источник: пункт связан с конкретной записью.'
                  : 'Связи с записью другого модуля нет — пункт внесён вручную.'}
              </dd>
            </div>
          </dl>
        ) : null}
      </SheetContent>
    </Sheet>
  )
}