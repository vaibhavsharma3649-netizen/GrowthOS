import type { ReactNode } from "react";
import { motion } from "motion/react";
import { PrimaryButton } from "./Buttons";

interface AdventureCardProps {
  title: string;
  description: string;
  ctaLabel: string;
  onAction: () => void;
  visual: ReactNode;
  variant?: "developer" | "business";
  delay?: number;
}

export function AdventureCard({
  title,
  description,
  ctaLabel,
  onAction,
  visual,
  variant = "developer",
  delay = 0,
}: AdventureCardProps) {
  return (
    <motion.article
      className={`lp-adventure-card${variant === "business" ? " is-business" : ""}`}
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.5, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      <div>
        <h3>{title}</h3>
        <p>{description}</p>
        <div style={{ marginTop: 20 }}>
          <PrimaryButton onClick={onAction}>{ctaLabel}</PrimaryButton>
        </div>
      </div>
      {visual}
    </motion.article>
  );
}

export function AdventureSection({ onOpenAuth }: { onOpenAuth: (demo?: boolean) => void }) {
  return (
    <section className="lp-adventure" id="adventure">
      <div className="lp-container">
        <div className="lp-section-head">
          <h2>
            Choose Your <span className="lp-green-editorial">Adventure</span>
          </h2>
          <p>
            Whether you engineer outbound pipelines or lead growth strategy, SVC Growth OS adapts
            to your workflow.
          </p>
        </div>

        <div className="lp-adventure-grid">
          <AdventureCard
            title="For developers & builders"
            description="Configure custom specialist agents, connect open-data lead discovery, and orchestrate multi-stage growth workflows."
            ctaLabel="Explore Agent Studio"
            onAction={() => onOpenAuth(true)}
            delay={0.05}
            visual={
              <div className="lp-code-visual" aria-hidden="true">
                <div className="lp-code-dots">
                  <span />
                  <span />
                  <span />
                </div>
                <div>
                  <span style={{ color: "#00D995" }}>const</span> task = await growth.run(&#123;
                </div>
                <div style={{ paddingLeft: 14 }}>
                  url: <span style={{ color: "#78D9B1" }}>&quot;https://stripe.com&quot;</span>,
                </div>
                <div style={{ paddingLeft: 14 }}>
                  agents: [<span style={{ color: "#78D9B1" }}>&quot;Research&quot;</span>,{" "}
                  <span style={{ color: "#78D9B1" }}>&quot;Creative&quot;</span>,{" "}
                  <span style={{ color: "#78D9B1" }}>&quot;CFO&quot;</span>]
                </div>
                <div>&#125;);</div>
              </div>
            }
          />

          <AdventureCard
            variant="business"
            title="For business & growth teams"
            description="Turn any website URL into researched positioning, ad creatives, scored leads, and ROI-backed pipeline metrics."
            ctaLabel="Launch a Campaign"
            onAction={() => onOpenAuth(false)}
            delay={0.15}
            visual={
              <div className="lp-biz-visual" aria-hidden="true">
                <div className="lp-biz-row">
                  <span style={{ color: "#cbd5d0" }}>Lead Engine · Austin TX</span>
                  <span style={{ color: "#00D995", fontWeight: 600 }}>94 Fit Score</span>
                </div>
                <div className="lp-biz-row">
                  <span style={{ color: "#cbd5d0" }}>Campaign Draft · Q4 Demand</span>
                  <span style={{ color: "#78D9B1", fontWeight: 600 }}>Approved</span>
                </div>
                <div className="lp-biz-row">
                  <span style={{ color: "#cbd5d0" }}>Growth CFO · Projected ROI</span>
                  <span style={{ color: "#00D995", fontWeight: 600 }}>3.8x ROAS</span>
                </div>
              </div>
            }
          />
        </div>
      </div>
    </section>
  );
}
