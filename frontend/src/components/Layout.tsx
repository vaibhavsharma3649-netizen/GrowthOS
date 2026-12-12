import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import Badge from "./Badge";

const links = [
  { to: "/", label: "Command Center", end: true },
  { to: "/leads", label: "Leads" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/agents", label: "Agents" },
  { to: "/activity", label: "Activity" },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand-block">
          <div className="brand-mark">SVC</div>
          <div>
            <div className="brand-name">Growth OS</div>
            <div className="brand-sub">Northstar Agency</div>
          </div>
        </div>

        <nav className="nav">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.end}
              className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
            >
              {link.label}
            </NavLink>
          ))}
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
            Sign out
          </button>
        </div>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
