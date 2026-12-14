import { useState } from "react";
import { Menu, X } from "lucide-react";
import { motion } from "motion/react";
import BrandLogo from "../BrandLogo";
import { PrimaryButton, SecondaryButton } from "./Buttons";

interface NavbarProps {
  onOpenAuth: (demo?: boolean) => void;
  onScrollTo: (id: string) => void;
}

export function Navbar({ onOpenAuth, onScrollTo }: NavbarProps) {
  const [menuOpen, setMenuOpen] = useState(false);

  const navItems = [
    { label: "Products", target: "adventure" },
    { label: "Solutions", target: "ai-changing" },
    { label: "Resources", target: "genai-tasks" },
    { label: "Pricing", target: "adventure" },
  ];

  function handleNav(target: string) {
    setMenuOpen(false);
    onScrollTo(target);
  }

  return (
    <motion.header
      className="lp-nav"
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
    >
      <div className="lp-nav-inner">
        <a
          href="#top"
          className="lp-brand"
          onClick={(event) => {
            event.preventDefault();
            onScrollTo("top");
          }}
        >
          <BrandLogo size={28} />
          <span>SVC Growth OS</span>
        </a>

        <nav className="lp-nav-links" aria-label="Primary">
          {navItems.map((item) => (
            <button
              key={item.label}
              type="button"
              className="lp-nav-link"
              onClick={() => handleNav(item.target)}
            >
              {item.label}
            </button>
          ))}
        </nav>

        <div className="lp-nav-actions">
          <button
            type="button"
            className="lp-nav-link"
            onClick={() => handleNav("genai-tasks")}
          >
            Agents
          </button>
          <SecondaryButton onClick={() => onOpenAuth(true)}>
            Try Demo
          </SecondaryButton>
          <PrimaryButton onClick={() => onOpenAuth(false)}>
            Sign In
          </PrimaryButton>
        </div>

        <button
          type="button"
          className="lp-nav-mobile-btn"
          aria-label={menuOpen ? "Close menu" : "Open menu"}
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>

      {menuOpen && (
        <div className="lp-mobile-menu">
          {navItems.map((item) => (
            <button
              key={item.label}
              type="button"
              className="lp-nav-link"
              style={{ textAlign: "left", padding: "6px 0" }}
              onClick={() => handleNav(item.target)}
            >
              {item.label}
            </button>
          ))}
          <button
            type="button"
            className="lp-nav-link"
            style={{ textAlign: "left", padding: "6px 0" }}
            onClick={() => handleNav("genai-tasks")}
          >
            Agents
          </button>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginTop: 8 }}>
            <SecondaryButton onClick={() => { setMenuOpen(false); onOpenAuth(true); }}>
              Try Demo
            </SecondaryButton>
            <PrimaryButton onClick={() => { setMenuOpen(false); onOpenAuth(false); }}>
              Sign In
            </PrimaryButton>
          </div>
        </div>
      )}
    </motion.header>
  );
}
