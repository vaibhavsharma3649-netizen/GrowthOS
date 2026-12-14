import { Fingerprint, Sparkles } from "lucide-react";
import { motion } from "motion/react";

interface HeroSectionProps {
  onEnterWorkspace: () => void;
  onTryDemo: () => void;
}

const fadeUp = {
  hidden: { opacity: 0, y: 18 },
  visible: (delay: number) => ({
    opacity: 1,
    y: 0,
    transition: { duration: 0.6, delay, ease: [0.22, 1, 0.36, 1] as const },
  }),
};

export function HeroSection({ onEnterWorkspace, onTryDemo }: HeroSectionProps) {
  return (
    <section className="lp-hero" id="top">
      <div className="lp-hero-content">
        <h1 className="lp-hero-title">
          <motion.span
            style={{ display: "block" }}
            variants={fadeUp}
            initial="hidden"
            animate="visible"
            custom={0.05}
          >
            <span className="lp-hero-muted">The future</span>
          </motion.span>
          <motion.span
            style={{ display: "block" }}
            variants={fadeUp}
            initial="hidden"
            animate="visible"
            custom={0.14}
          >
            <span className="lp-hero-muted">of growth</span>
          </motion.span>
          <motion.span
            className="lp-hero-inline"
            variants={fadeUp}
            initial="hidden"
            animate="visible"
            custom={0.23}
          >
            <span className="lp-hero-muted">is</span>
            <motion.span
              className="lp-symbol-human"
              aria-hidden="true"
              animate={{ scale: [1, 1.06, 1], opacity: [0.85, 1, 0.85] }}
              transition={{ duration: 3.6, repeat: Infinity, ease: "easeInOut" }}
            >
              <Fingerprint size="0.82em" strokeWidth={1.6} />
            </motion.span>
            <span>human</span>
            <span className="lp-hero-muted">+</span>
            <motion.span
              className="lp-symbol-ai"
              aria-hidden="true"
              animate={{ rotate: [0, 8, -4, 0], scale: [1, 1.08, 1] }}
              transition={{ duration: 4.5, repeat: Infinity, ease: "easeInOut" }}
            >
              <Sparkles size="0.78em" strokeWidth={1.7} />
            </motion.span>
            <span className="lp-green">AI</span>
          </motion.span>
        </h1>

        <motion.p
          className="lp-hero-sub"
          variants={fadeUp}
          initial="hidden"
          animate="visible"
          custom={0.34}
        >
          Research any business URL, discover high-intent leads from open data, launch
          multi-channel campaigns, and collaborate with specialist AI agents in one Growth OS.
        </motion.p>

        <motion.div
          className="lp-hero-ctas"
          variants={fadeUp}
          initial="hidden"
          animate="visible"
          custom={0.44}
        >
          <button type="button" className="lp-cta-glow" onClick={onEnterWorkspace}>
            Enter Workspace
          </button>
          <button type="button" className="lp-btn-secondary" style={{ height: 46 }} onClick={onTryDemo}>
            Try Demo Account
          </button>
        </motion.div>
      </div>
    </section>
  );
}
