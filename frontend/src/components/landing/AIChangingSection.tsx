import { motion } from "motion/react";

export function ProfileDashboard() {
  return (
    <motion.div
      className="lp-profile-dash"
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.25 }}
      animate={{ y: [0, -4, 0] }}
      transition={{
        opacity: { duration: 0.5 },
        y: { duration: 5, repeat: Infinity, ease: "easeInOut" },
      }}
    >
      <div className="lp-profile-head">
        <img
          src="/mascots/portraits/orchestrator.png"
          alt="Elena Vance"
          className="lp-profile-avatar"
        />
        <div>
          <div style={{ fontSize: 13.5, fontWeight: 600, color: "#ffffff" }}>Elena Vance</div>
          <div style={{ fontSize: 11.5, color: "#858d88" }}>Head of Growth · Workspace Owner</div>
        </div>
      </div>

      <div className="lp-profile-certs">
        <div className="lp-cert-card">
          <div className="lp-cert-val">94 / 100</div>
          <div className="lp-cert-lbl">Avg. Lead Score</div>
        </div>
        <div className="lp-cert-card">
          <div className="lp-cert-val">12 Active</div>
          <div className="lp-cert-lbl">Approved Campaigns</div>
        </div>
      </div>

      <div className="lp-skill-tags">
        <span className="lp-skill-tag">Competitor Analyst</span>
        <span className="lp-skill-tag">Creative Director</span>
        <span className="lp-skill-tag">Growth CFO</span>
      </div>
    </motion.div>
  );
}

export function AIChangingSection() {
  const statements = [
    "advances daily.",
    "is becoming a part of everything.",
    "will execute more mundane growth tasks.",
  ];

  return (
    <section className="lp-editorial" id="ai-changing">
      <div className="lp-container">
        <motion.h2
          className="lp-editorial-heading"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.2 }}
          transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        >
          <span className="lp-green-editorial">AI Changing</span>
          <br />
          Growth &amp; Outbound
        </motion.h2>

        <div className="lp-editorial-grid">
          <div className="lp-statements">
            {statements.map((line, index) => (
              <motion.div
                key={line}
                className="lp-statement"
                initial={{ opacity: 0, x: -16 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={{ duration: 0.45, delay: index * 0.1, ease: [0.22, 1, 0.36, 1] }}
              >
                <p>
                  <span className="lp-green-editorial" style={{ fontWeight: 500 }}>
                    GenAI
                  </span>{" "}
                  {line}
                </p>
              </motion.div>
            ))}
          </div>

          <div className="lp-photo-stage">
            <motion.div
              className="lp-photo-frame"
              initial={{ opacity: 0, scale: 0.98 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
            >
              <img
                src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=1000&q=80"
                alt="Growth strategist reviewing AI campaign intelligence"
                loading="lazy"
              />
            </motion.div>
            <ProfileDashboard />
          </div>
        </div>
      </div>
    </section>
  );
}
