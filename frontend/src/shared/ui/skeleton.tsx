import { cn } from "cn"

function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="skeleton"
      className={cn(
        "relative overflow-hidden rounded-md bg-secondary",
        "ring-1 ring-border/70",
        "after:absolute after:inset-0 after:w-2/3 after:animate-skeleton-shimmer after:bg-linear-to-r after:from-transparent after:via-foreground/16 after:to-transparent",
        "dark:bg-muted dark:after:via-foreground/20",
        className,
      )}
      {...props}
    />
  )
}

export { Skeleton }
