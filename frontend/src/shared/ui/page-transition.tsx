import { motion, useReducedMotion } from 'framer-motion'
import type { ReactNode } from 'react'

type PageTransitionProps = {
  children: ReactNode
  transitionKey: string
}

/** Лёгкий fade при смене страницы. При prefers-reduced-motion — без сдвига. */
export function PageTransition({ children, transitionKey }: PageTransitionProps) {
  const reduce = useReducedMotion() === true

  return (
    <motion.div
      key={transitionKey}
      initial={reduce ? false : { opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reduce ? 0 : 0.32, ease: 'easeOut' }}
    >
      {children}
    </motion.div>
  )
}
