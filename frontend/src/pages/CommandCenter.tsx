import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import TaskTimeline from "../components/TaskTimeline";
import type { Agent, AgentReply, Brand, IntegrationsResponse, Task } from "../types";

type SupervisorResult =
  | { mode: "agent"; agent: Agent; reply: AgentReply }
  | { mode: "task"; task_id: string };

const examples = [
  "Increase qualified demo bookings for mid-market SaaS",
  "Launch a demand-gen campaign for finance leaders",
  "Win back churned customers with a billing offer",
];

export default function CommandCenter() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [brandId, setBrandId] = useState("");
  const [objective, setObjective] = useState(examples[0]);
  const [businessUrl, setBusinessUrl] = useState("https://stripe.com");
  const [task, setTask] = useState<Task | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const [ask, setAsk] = useState("@Growth CFO what is our CPL and ROI?");
  const [asking, setAsking] = useState(false);
  const [agentReply, setAgentReply] = useState<{ agent: Agent; reply: AgentReply } | null>(null);
  const [llmConfigured, setLlmConfigured] = useState(false);
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    apiFetch<Brand[]>("/api/brands")
      .then((rows) => {
        setBrands(rows);
        if (rows.length > 0) {
          setBrandId((current) => current || rows[0].id);
          setBusinessUrl((current) => (current === "https://stripe.com" ? rows[0].website_url : current));
        }
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load brands"));
    apiFetch<IntegrationsResponse>("/api/integrations")
      .then((res) => {
        const openai = res.items.find((item) => item.provider === "openai");
        setLlmConfigured(Boolean(openai && (openai.configured || openai.is_connected)));
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!taskId) return;
    let cancelled = false;
    const load = async () => {
      try {
        const next = await apiFetch<Task>(`/api/tasks/${taskId}`);
        if (cancelled) return;
        setTask(next);
        if (["completed", "failed", "cancelled"].includes(next.status)) {
          if (pollRef.current) window.clearInterval(pollRef.current);
          pollRef.current = null;
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Could not load task");
      }
    };
    load();
    pollRef.current = window.setInterval(load, 1000);
    return () => {
      cancelled = true;
      if (pollRef.current) window.clearInterval(pollRef.current);
      pollRef.current = null;
    };
  }, [taskId]);

  async function runWorkflow(event: FormEvent) {
    event.preventDefault();
    if (!brandId) {
      setError("Select or create a brand first.");
      return;
    }
    setStarting(true);
    setError("");
    setAgentReply(null);
    try {
      const created = await apiFetch<Task>("/api/tasks", {
        method: "POST",
        body: JSON.stringify({ brand_id: brandId, objective, business_url: businessUrl }),
      });
      setTask(created.status ? created : null);
      setTaskId(created.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not start the workflow");
    } finally {
      setStarting(false);
    }
  }

  async function askSupervisor(event: FormEvent) {
    event.preventDefault();
    if (!brandId || !ask.trim()) return;
    setAsking(true);
    setError("");
    try {
      const result = await apiFetch<SupervisorResult>("/api/supervisor/message", {
        method: "POST",
        body: JSON.stringify({ brand_id: brandId, message: ask }),
      });
      if (result.mode === "agent") {
        setAgentReply({ agent: result.agent, reply: result.reply });
        setTask(null);
        setTaskId(null);
      } else {
        setAgentReply(null);
        setTaskId(result.task_id);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not reach the supervisor");
    } finally {
      setAsking(false);
    }
  }

  const campaignId = task?.output?.campaign_id as string | undefined;

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Command Center</p>
          <h1>Run the growth workflow</h1>
          <p className="muted">
            One URL and one objective. Get cited research, a strategy, three copy variants, and
            three visuals — then approve what ships.
          </p>
        </div>
        <div className="row">
          <Badge tone="simulated">Simulated data labelled</Badge>
          <Badge tone="info">{brands.length} brand{brands.length === 1 ? "" : "s"}</Badge>
        </div>
      </header>

      {error && <div className="error-box">{error}</div>}

      <div className="grid two">
        <form className="panel form" onSubmit={runWorkflow}>
          <div className="panel-head">
            <h2>New campaign</h2>
            <Badge tone="info">Free providers</Badge>
          </div>
          <label className="field">
            <span>Brand</span>
            <select value={brandId} onChange={(event) => setBrandId(event.target.value)}>
              {brands.map((brand) => (
                <option key={brand.id} value={brand.id}>
                  {brand.name} — {brand.industry || "no industry"}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>Business URL</span>
            <input
              value={businessUrl}
              onChange={(event) => setBusinessUrl(event.target.value)}
              placeholder="https://stripe.com"
            />
          </label>
          <label className="field">
            <span>Objective</span>
            <textarea value={objective} onChange={(event) => setObjective(event.target.value)} />
          </label>
          <div className="chips">
            {examples.map((example) => (
              <button
                type="button"
                className="chip"
                key={example}
                onClick={() => setObjective(example)}
              >
                {example}
              </button>
            ))}
          </div>
          <button className="button primary" type="submit" disabled={starting || !brandId}>
            {starting ? "Starting…" : "Run growth workflow"}
          </button>
          <p className="muted small">
            Research uses a live fetch when possible and falls back to a labelled fixture if the
            site is unreachable. Images try free Pollinations and fall back to a local SVG.
          </p>
        </form>

        <form className="panel form" onSubmit={askSupervisor}>
          <div className="panel-head">
            <h2>Ask an agent</h2>
            <Badge tone={llmConfigured ? "success" : "simulated"}>
              {llmConfigured ? "NVIDIA Build LLM" : "Demo LLM"}
            </Badge>
          </div>
          <label className="field">
            <span>Message</span>
            <textarea value={ask} onChange={(event) => setAsk(event.target.value)} />
          </label>
          <div className="chips">
            {["@Growth CFO what is our CPL and ROI?", "@Competitor Analyst compare our positioning", "@Creative Director critique the campaign"].map(
              (example) => (
                <button type="button" className="chip" key={example} onClick={() => setAsk(example)}>
                  {example}
                </button>
              ),
            )}
          </div>
          <button className="button ghost" type="submit" disabled={asking || !brandId}>
            {asking ? "Thinking…" : "Send to supervisor"}
          </button>
          <p className="muted small">
            Use <code>@Name</code> to route to a specialist. A plain objective starts a campaign
            workflow instead.
          </p>

          {agentReply && (
            <div className="card">
              <div className="spread" style={{ marginBottom: 8 }}>
                <strong>{agentReply.agent.name}</strong>
                <Badge tone="simulated">Simulated</Badge>
              </div>
              <p style={{ whiteSpace: "pre-wrap", lineHeight: 1.6, fontSize: 13 }}>
                {agentReply.reply.message.content}
              </p>
              {agentReply.reply.message.tool_calls.length > 0 && (
                <div className="tool-chips">
                  {agentReply.reply.message.tool_calls.map((call) => (
                    <span className="tool-chip" key={`${call.name}-${call.summary}`}>
                      {call.name}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}
        </form>
      </div>

      <TaskTimeline task={task} />

      {campaignId && (
        <div className="panel spread">
          <div>
            <h3>Campaign draft ready</h3>
            <p className="muted small">Review the strategy, creatives, and sources, then approve or reject.</p>
          </div>
          <Link className="button primary" to={`/campaigns/${campaignId}`}>
            Open campaign review
          </Link>
        </div>
      )}
    </div>
  );
}
