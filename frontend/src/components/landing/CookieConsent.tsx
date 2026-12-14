import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";

const STORAGE_KEY = "svc_cookie_consent";

export function CookieConsent({ onPrivacyClick }: { onPrivacyClick: () => void }) {
  const [visible, setVisible] = useState(() => !window.localStorage.getItem(STORAGE_KEY));

  function handleChoice(value: "accepted" | "declined") {
    window.localStorage.setItem(STORAGE_KEY, value);
    setVisible(false);
  }

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          className="lp-cookie"
          role="region"
          aria-label="Cookie consent"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 24 }}
          transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
        >
          <div className="lp-cookie-text">
            We use essential cookies to keep your workspace session secure.{" "}
            <button type="button" className="lp-cookie-link" onClick={onPrivacyClick}>
              Privacy policy
            </button>
          </div>
          <div className="lp-cookie-actions">
            <button type="button" className="lp-cookie-decline" onClick={() => handleChoice("declined")}>
              Decline
            </button>
            <button type="button" className="lp-cookie-accept" onClick={() => handleChoice("accepted")}>
              Accept
            </button>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
