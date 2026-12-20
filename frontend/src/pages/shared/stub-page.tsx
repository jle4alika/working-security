type StubPageProps = {
  title: string
  hint?: string
}

export function StubPage({ title, hint = 'Вернитесь в меню и выберите другой раздел.' }: StubPageProps) {
  return (
    <main className="flex min-h-svh flex-col items-center justify-center gap-2 p-6 text-center">
      <h1 className="text-2xl font-medium tracking-tight">{title}</h1>
      <p className="text-muted-foreground max-w-md">{hint}</p>
    </main>
  )
}