import type { PropsWithChildren } from 'react'
import { createContext, useContext, useEffect, useMemo, useState } from 'react'

type MotionPreferenceContextValue = {
  reducedMotion: boolean
}

const MotionPreferenceContext = createContext<MotionPreferenceContextValue>({
  reducedMotion: false,
})

export function useMotionPreference(): MotionPreferenceContextValue {
  return useContext(MotionPreferenceContext)
}

export function MotionProvider({ children }: PropsWithChildren) {
  const [reducedMotion, setReducedMotion] = useState(false)

  useEffect(() => {
    const media = window.matchMedia('(prefers-reduced-motion: reduce)')
    const apply = () => {
      const active = media.matches
      setReducedMotion(active)
      document.documentElement.classList.toggle('reduce-motion', active)
    }
    apply()
    media.addEventListener('change', apply)
    return () => media.removeEventListener('change', apply)
  }, [])

  const value = useMemo(() => ({ reducedMotion }), [reducedMotion])

  return (
    <MotionPreferenceContext.Provider value={value}>{children}</MotionPreferenceContext.Provider>
  )
}