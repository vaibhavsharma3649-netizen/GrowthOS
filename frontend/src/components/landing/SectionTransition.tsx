import type { ReactNode } from "react";
import { motion } from "motion/react";

export function SectionTransition({ children }: { children: ReactNode }) {
  return (
    <motion.div
      className="lp-white-panel"
      initial={{ opacity: 0.92, y: 28 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.05 }}
      transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}
