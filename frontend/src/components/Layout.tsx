import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bot,
  Compass,
  History,
  LogOut,
  SlidersHorizontal,
  Users,
  Zap,
} from "lucide-react";
import { useAuth } from "../auth";
import Badge from "./Badge";
import BrandLogo from "./BrandLogo";

const workspaceLinks = [
  { to: "/", label: "Command Center", end: true, icon: Zap },
  { to: "/leads", label: "Leads", icon: Users },
  { to: "/discover", label: "Lead Engine", icon: Compass },
  { to: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { to: "/agents", label: "Agents", icon: Bot },
  { to: "/activity", label: "Activity", icon: History },
];

const settingsLinks = [{ to: "/integrations", label: "Integrations", icon: SlidersHorizontal }];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand-block">
          <BrandLogo size={32} />
          <div>
            <div className="brand-name">Growth OS</div>
            <div className="brand-sub">Northstar Agency</div>
          </div>
        </div>

        <nav className="nav">
          <div className="nav-group">
            <span className="nav-label">Workspace</span>
            {workspaceLinks.map(({ to, label, end, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
              >
                <Icon size={16} strokeWidth={1.8} className="nav-icon" aria-hidden="true" />
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
          <div className="nav-group">
            <span className="nav-label">Configure</span>
            {settingsLinks.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
              >
                <Icon size={16} strokeWidth={1.8} className="nav-icon" aria-hidden="true" />
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
        </nav>

        <div className="sidebar-foot">
          <Badge tone="simulated" title="Fixtures, fallbacks, and synthetic metrics are labelled">
            Simulated data
          </Badge>
          <div className="user-card">
            <div className="avatar">{user?.email?.[0]?.toUpperCase() ?? "D"}</div>
            <div className="user-meta">
              <div className="user-email">{user?.email}</div>
              <div className="muted small">{user?.role}</div>
            </div>
          </div>
          <button
            className="button ghost full"
            onClick={() => {
              logout();
              navigate("/login");
            }}
          >
            <LogOut size={15} strokeWidth={1.8} aria-hidden="true" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
