import { Navigate, Route, Routes } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "./auth";
import Layout from "./components/Layout";
import Activity from "./pages/Activity";
import AgentWorkspace from "./pages/AgentWorkspace";
import Agents from "./pages/Agents";
import Campaign from "./pages/Campaign";
import CommandCenter from "./pages/CommandCenter";
import Dashboard from "./pages/Dashboard";
import Discover from "./pages/Discover";
import Integrations from "./pages/Integrations";
import Leads from "./pages/Leads";
import Login from "./pages/Login";
import PublicLeadForm from "./pages/PublicLeadForm";
import Setup from "./pages/Setup";

function Protected({ children }: { children: ReactNode }) {
  const { token, loading } = useAuth();
  if (loading) {
    return (
      <div className="center-screen">
        <div className="spinner" />
        <p className="muted">Loading workspace…</p>
      </div>
    );
  }
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/f/:brandId" element={<PublicLeadForm />} />
      <Route
        path="/agents"
        element={
          <Protected>
            <AgentWorkspace />
          </Protected>
        }
      />
      <Route
        path="/agents/:agentId"
        element={
          <Protected>
            <AgentWorkspace />
          </Protected>
        }
      />
      <Route
        element={
          <Protected>
            <Layout />
          </Protected>
        }
      >
        <Route path="/" element={<CommandCenter />} />
        <Route path="/setup" element={<Setup />} />
        <Route path="/campaigns/:id" element={<Campaign />} />
        <Route path="/leads" element={<Leads />} />
        <Route path="/discover" element={<Discover />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/agents/manage" element={<Agents />} />
        <Route path="/activity" element={<Activity />} />
        <Route path="/integrations" element={<Integrations />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
