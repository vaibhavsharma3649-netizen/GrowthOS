import { motion } from "motion/react";

interface FloatingTaskCardProps {
  title: string;
  description: string;
  status: string;
  timestamp: string;
  delay?: number;
}

export function FloatingTaskCard({
  title,
  description,
  status,
  timestamp,
  delay = 0,
}: FloatingTaskCardProps) {
  return (
    <motion.div
      className="lp-task-card"
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.45, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      <div className="lp-task-top">
        <span className="lp-task-status">
          <span className="lp-task-dot" aria-hidden="true" />
          {status}
        </span>
        <span className="lp-task-time">{timestamp}</span>
      </div>
      <div className="lp-task-title">{title}</div>
      <div className="lp-task-desc">{description}</div>
    </motion.div>
  );
}

export function GenAIFeatureSection() {
  return (
    <section className="lp-dark-feature" id="genai-tasks">
      <div className="lp-container">
        <div className="lp-dark-grid">
          <motion.div
            className="lp-dark-left"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
          >
            <h2>
              <span className="lp-green">GenAI</span> will execute more mundane growth tasks
            </h2>
            <p>
              Stop spending hours researching competitors, formatting lead lists, and drafting
              first-pass creatives. Delegate repetitive execution to specialized agents and focus
              on strategy and approvals.
            </p>
          </motion.div>

          <div className="lp-dark-photo-wrap">
            <motion.div
              className="lp-dark-photo"
              initial={{ opacity: 0, scale: 0.98 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
            >
              <img
                src="https://images.unsplash.com/photo-1519389950473-47ba0277781c?auto=format&fit=crop&w=1100&q=80"
                alt="Operator working with automated AI workflows"
                loading="lazy"
              />
            </motion.div>

            <div className="lp-task-stack">
              <FloatingTaskCard
                title="Competitor Research"
                description="Extracted 6 positioning angles & pricing signals."
                status="Completed"
                timestamp="2m ago"
                delay={0.08}
              />
              <FloatingTaskCard
                title="Creative Variants"
                description="Generated 3 ad visuals & 30s video script."
                status="Completed"
                timestamp="1m ago"
                delay={0.16}
              />
              <FloatingTaskCard
                title="Open-Data Leads"
                description="Scored 42 local accounts for ICP fit."
                status="Verified"
                timestamp="Just now"
                delay={0.24}
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
