import { AppProviders } from '@/app/providers/app-providers'
import { AppRoutes } from '@/app/routes/app-routes'
import '@/index.css'

export function App() {
  return (
    <AppProviders>
      <AppRoutes />
    </AppProviders>
  )
}