import { Navigate, Route } from 'react-router-dom'

import { modulePathSegment } from '@/shared/config/module-routes'
import { MODULE_DEFINITIONS } from '@/shared/config/modules'

/**
 * Старые и маркетинговые URL вида /cabinet/:orgId/instructions → /m03.
 */
export const cabinetModuleSlugRoutes = (
  <>
    {MODULE_DEFINITIONS.map((module) => {
      const segment = modulePathSegment(module.code)
      return (
        <Route
          key={module.slug}
          path={`${module.slug}/*`}
          element={<Navigate to={`../${segment}`} replace />}
        />
      )
    })}
  </>
)