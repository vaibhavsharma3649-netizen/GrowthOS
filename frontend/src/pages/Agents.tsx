import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import AgentChatDrawer from "../components/AgentChatDrawer";
import type { Agent } from "../types";

const TOOLS = ["brand_context", "campaign_data", "lead_data", "calculator", "web_research"];

const emptyForm = {
  name: "",
  description: "",
  system_prompt: "",
  tools: ["brand_context"] as string[],
};

export default function Agents() {
  const { id } = useParams();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Agent | null>(null);
  const [form, setForm] = useState(emptyForm);
  const [chatAgent, setChatAgent] = useState<Agent | null>(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      const rows = await apiFetch<Agent[]>("/api/agents");
      setAgents(rows);
      if (id) {
        const target = rows.find((agent) => agent.id === id);
        if (target) setChatAgent(target);
      }
      setError("");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not load agents");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function startCreate() {
    setEditing(null);
    setForm(emptyForm);
    setShowForm(true);
  }

  function startEdit(agent: Agent) {
    setEditing(agent);
    setForm({
      name: agent.name,
      description: agent.description,
      system_prompt: agent.system_prompt,
      tools: agent.tools,
    });
    setShowForm(true);
  }

  function toggleTool(tool: string) {
    setForm((current) => ({
      ...current,
      tools: current.tools.includes(tool)
        ? current.tools.filter((item) => item !== tool)
        : [...current.tools, tool],
    }));
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      if (editing) {
        await apiFetch<Agent>(`/api/agents/${editing.id}`, {
          method: "PATCH",
          body: JSON.stringify(form),
        });
      } else {
        await apiFetch<Agent>("/api/agents", {
          method: "POST",
          body: JSON.stringify(form),
        });
      }
      setShowForm(false);
      setEditing(null);
      setForm(emptyForm);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not save agent");
    } finally {
      setBusy(false);
    }
  }

  async function toggleEnabled(agent: Agent) {
    try {
      const updated = await apiFetch<Agent>(`/api/agents/${agent.id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_enabled: !agent.is_enabled }),
      });
      setAgents((current) => current.map((row) => (row.id === updated.id ? updated : row)));
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not update agent");
    }
  }

  async function remove(agent: Agent) {
    if (!window.confirm(`Delete ${agent.name}?`)) return;
    try {
      await apiFetch(`/api/agents/${agent.id}`, { method: "DELETE" });
      setAgents((current) => current.filter((row) => row.id !== agent.id));
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not delete agent");
    }
  }

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Agents</p>
          <h1>Your specialist team</h1>
          <p className="muted">
            Built-in specialists plus your own Grok-style agents. The Growth CFO answers finance and
            ROI questions from workspace numbers.
          </p>
        </div>
        <button className="button primary" onClick={startCreate}>New agent</button>
      </header>

      {error && <div className="error-box">{error}</div>}

      {showForm && (
        <form className="panel form" onSubmit={submit}>
          <div className="panel-head">
            <h2>{editing ? `Edit ${editing.name}` : "Create an agent"}</h2>
            <Badge tone={editing ? "info" : "success"}>{editing ? "Editing" : "Custom"}</Badge>
          </div>
          <div className="grid two" style={{ gap: 12 }}>
            <label className="field">
              <span>Name</span>
              <input required value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
            </label>
            <label className="field">
              <span>Description</span>
              <input value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} />
            </label>
          </div>
          <label className="field">
            <span>System prompt</span>
            <textarea
              value={form.system_prompt}
              onChange={(event) => setForm({ ...form, system_prompt: event.target.value })}
              placeholder="You are a finance specialist. Answer with numbers and state assumptions."
            />
          </label>
          <div>
            <span className="field"><span>Tools</span></span>
            <div className="chips" style={{ marginTop: 6 }}>
              {TOOLS.map((tool) => (
                <button
                  type="button"
                  key={tool}
                  className={`chip${form.tools.includes(tool) ? " active" : ""}`}
                  onClick={() => toggleTool(tool)}
                  style={form.tools.includes(tool) ? { borderColor: "#4d8dff", color: "#b9d2ff" } : undefined}
                >
                  {tool}
                </button>
              ))}
            </div>
          </div>
          <div className="row">
            <button className="button primary" type="submit" disabled={busy || !form.name.trim()}>
              {editing ? "Save changes" : "Create agent"}
            </button>
            <button className="button ghost" type="button" onClick={() => { setShowForm(false); setEditing(null); }}>
              Cancel
            </button>
          </div>
        </form>
      )}

      {loading ? (
        <div className="empty">Loading agents…</div>
      ) : agents.length === 0 ? (
        <div className="empty">No agents yet. Create your first specialist.</div>
      ) : (
        <div className="agent-grid">
          {agents.map((agent) => (
            <article className="agent-card" key={agent.id}>
              <div className="spread">
                <h3>
                  {agent.name}
                  <Badge tone={agent.is_builtin ? "info" : "success"}>
                    {agent.is_builtin ? "Built-in" : "Custom"}
                  </Badge>
                </h3>
                <Badge tone={agent.is_enabled ? "success" : "danger"}>
                  {agent.is_enabled ? "Enabled" : "Disabled"}
                </Badge>
              </div>
              <p className="agent-desc">{agent.description || "No description yet."}</p>
              <div className="tag-list">
                {agent.tools.map((tool) => <span className="tag" key={tool}>{tool}</span>)}
              </div>
              <label className="switch">
                <input type="checkbox" checked={agent.is_enabled} onChange={() => toggleEnabled(agent)} />
                Enabled
              </label>
              <div className="row">
                <button className="button primary small" onClick={() => setChatAgent(agent)}>Chat</button>
                <button className="button ghost small" onClick={() => startEdit(agent)}>Edit</button>
                {!agent.is_builtin && (
                  <button className="button danger small" onClick={() => remove(agent)}>Delete</button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}

      {chatAgent && <AgentChatDrawer agent={chatAgent} onClose={() => setChatAgent(null)} />}
    </div>
  );
}
