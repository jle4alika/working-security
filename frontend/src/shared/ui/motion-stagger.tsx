import { motion, useReducedMotion } from 'framer-motion'
import type { ReactNode } from 'react'

type MotionStaggerProps = {
  children: ReactNode
  className?: string
}

/** Появление карточек по очереди. Прямые потомки — MotionStaggerItem. */
export function MotionStagger({ children, className }: MotionStaggerProps) {
  const reduce = useReducedMotion() === true

  return (
    <motion.div
      className={className}
      initial="hidden"
      animate="show"
      variants={{
        hidden: {},
        show: {
          transition: {
            staggerChildren: reduce ? 0 : 0.05,
            delayChildren: reduce ? 0 : 0.04,
          },
        },
      }}
    >
      {children}
    </motion.div>
  )
}

export function MotionStaggerItem({ children, className }: MotionStaggerProps) {
  const reduce = useReducedMotion() === true

  return (
    <motion.div
      className={className}
      variants={{
        hidden: reduce ? { opacity: 1, y: 0 } : { opacity: 0, y: 12 },
        show: {
          opacity: 1,
          y: 0,
          transition: { duration: reduce ? 0 : 0.35, ease: 'easeOut' },
        },
      }}
    >
      {children}
    </motion.div>
  )
}
