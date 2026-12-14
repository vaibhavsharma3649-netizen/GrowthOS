import { useEffect, useMemo, useRef, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  AGENT_IDENTITIES,
  STATUS_LABELS,
  deriveAgentStates,
  deriveWorkflowStages,
  findAgent,
  isActiveStatus,
  latestActiveAgent,
  specialistMascotKey,
  statusClass,
  type AgentRuntime,
  type AgentStatus,
  type ConversationTarget,
  type MascotFamily,
} from "../agentWorkspace";
import { ApiError, apiFetch } from "../api";
import { useAuth } from "../auth";
import AgentMascot from "../components/AgentMascot";
import BrandLogo from "../components/BrandLogo";
import FormattedMessage from "../components/FormattedMessage";
import type { Agent, AgentReply, Brand, IntegrationsResponse, Task } from "../types";

type SupervisorResult =
  | { mode: "agent"; agent: Agent; reply: AgentReply }
  | { mode: "task"; task_id: string };

type MessageRole = "user" | "assistant" | "system";

interface LocalMessage {
  id: string;
  role: MessageRole;
  content: string;
  createdAt: string;
  speaker?: string;
  mascotKey?: string;
  family?: MascotFamily;
  toolCalls?: { name: string; summary: string }[];
  taskId?: string;
}

interface LocalConversation {
  id: string;
  title: string;
  target: ConversationTarget;
  messages: LocalMessage[];
  createdAt: string;
  updatedAt: string;
  taskId?: string;
  backendConversationId?: string;
}

const CONVERSATIONS_KEY = "svc_agent_conversations_v1";

const STATUS_RANK: Record<AgentStatus, number> = {
  working: 0,
  thinking: 1,
  waiting: 2,
  approval_required: 3,
  completed: 4,
  failed: 5,
  idle: 6,
};

function messageId(): string {
  return `m-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

function conversationId(): string {
  return `c-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

function titleFromMessage(text: string): string {
  const clean = text.replace(/\s+/g, " ").trim();
  return clean.length > 54 ? `${clean.slice(0, 54).trimEnd()}...` : clean || "New conversation";
}

function makeMessage(
  role: MessageRole,
  content: string,
  extra: Partial<LocalMessage> = {},
): LocalMessage {
  return {
    id: messageId(),
    role,
    content,
    createdAt: new Date().toISOString(),
    ...extra,
  };
}

function createConversation(target: ConversationTarget, text: string): LocalConversation {
  const now = new Date().toISOString();
  return {
    id: conversationId(),
    title: titleFromMessage(text),
    target,
    messages: [],
    createdAt: now,
    updatedAt: now,
  };
}

function loadConversations(): LocalConversation[] {
  try {
    const raw = window.localStorage.getItem(CONVERSATIONS_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((row): row is LocalConversation => {
        if (!row || typeof row !== "object") return false;
        const candidate = row as Partial<LocalConversation>;
        return (
          typeof candidate.id === "string" &&
          typeof candidate.title === "string" &&
          Array.isArray(candidate.messages) &&
          Boolean(candidate.target)
        );
      })
      .slice(0, 24);
  } catch {
    return [];
  }
}

function saveConversations(rows: LocalConversation[]) {
  try {
    window.localStorage.setItem(CONVERSATIONS_KEY, JSON.stringify(rows.slice(0, 24)));
  } catch {
    // Local history is a convenience; the workspace still works without it.
  }
}

function timeAgo(iso: string): string {
  const then = new Date(iso).getTime();
  if (Number.isNaN(then)) return "";
  const diff = Math.max(0, Date.now() - then);
  const minutes = Math.floor(diff / 60_000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return new Date(iso).toLocaleDateString();
}

function formatTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function targetName(target: ConversationTarget, agents: Agent[]): string {
  if (target.kind === "runtime") return findAgent(target.key)?.name ?? "Agent";
  return agents.find((agent) => agent.id === target.agentId)?.name ?? "Specialist";
}

function targetIsSelected(
  target: ConversationTarget,
  kind: ConversationTarget["kind"],
  key: string,
): boolean {
  if (target.kind !== kind) return false;
  if (target.kind === "runtime") return target.key === key;
  return target.agentId === key;
}

export default function AgentWorkspace() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { agentId } = useParams();

  const [brands, setBrands] = useState<Brand[]>([]);
  const [brandId, setBrandId] = useState("");
  const [agents, setAgents] = useState<Agent[]>([]);
  const [task, setTask] = useState<Task | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [conversations, setConversations] = useState<LocalConversation[]>(loadConversations);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [draftTarget, setDraftTarget] = useState<ConversationTarget>({
    kind: "runtime",
    key: "orchestrator",
  });
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [contextOpen, setContextOpen] = useState(false);
  const [llmConfigured, setLlmConfigured] = useState(false);
  const logRef = useRef<HTMLDivElement | null>(null);
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      apiFetch<Brand[]>("/api/brands"),
      apiFetch<Agent[]>("/api/agents"),
      apiFetch<IntegrationsResponse>("/api/integrations").catch(() => null),
    ])
      .then(([brandRows, agentRows, integrations]) => {
        if (cancelled) return;
        setBrands(brandRows);
        setAgents(agentRows);
        if (brandRows.length > 0) setBrandId(brandRows[0].id);
        const openai = integrations?.items.find((item) => item.provider === "openai");
        setLlmConfigured(Boolean(openai && (openai.configured || openai.is_connected)));
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.detail : "Could not load the workspace");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!agentId) return;
    const runtime = findAgent(agentId);
    if (runtime) {
      setDraftTarget({ kind: "runtime", key: runtime.key });
      setActiveConversationId(null);
      return;
    }
    const specialist = agents.find((agent) => agent.id === agentId);
    if (specialist) {
      setDraftTarget({ kind: "specialist", agentId: specialist.id });
      setActiveConversationId(null);
    }
  }, [agentId, agents]);

  useEffect(() => {
    saveConversations(conversations);
  }, [conversations]);

  useEffect(() => {
    if (!brandId) return;
    let cancelled = false;
    setTask(null);
    setTaskId(null);
    apiFetch<Task[]>(`/api/tasks?brand_id=${encodeURIComponent(brandId)}`)
      .then((rows) => {
        if (cancelled || rows.length === 0) return;
        return apiFetch<Task>(`/api/tasks/${rows[0].id}`).then((next) => {
          if (cancelled) return;
          setTask(next);
          setTaskId(["queued", "running"].includes(next.status) ? next.id : null);
        });
      })
      .catch(() => {
        // The workspace can run without a previous task.
      });
    return () => {
      cancelled = true;
    };
  }, [brandId]);

  useEffect(() => {
    if (!taskId) return;
    let cancelled = false;
    const refresh = async () => {
      try {
        const next = await apiFetch<Task>(`/api/tasks/${taskId}`);
        if (cancelled) return;
        setTask(next);
        if (["completed", "failed", "cancelled"].includes(next.status)) {
          if (pollRef.current) window.clearInterval(pollRef.current);
          pollRef.current = null;
          setTaskId(null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.detail : "Could not refresh the run");
        }
      }
    };
    refresh();
    pollRef.current = window.setInterval(refresh, 1200);
    return () => {
      cancelled = true;
      if (pollRef.current) window.clearInterval(pollRef.current);
      pollRef.current = null;
    };
  }, [taskId]);

  const runtimeStates = useMemo(() => deriveAgentStates(task), [task]);
  const stageStates = useMemo(() => deriveWorkflowStages(task), [task]);
  const activeConversation = useMemo(
    () => conversations.find((conversation) => conversation.id === activeConversationId) ?? null,
    [conversations, activeConversationId],
  );
  const target = activeConversation?.target ?? draftTarget;
  const brand = brands.find((row) => row.id === brandId) ?? null;
  const selectedRuntime = target.kind === "runtime" ? findAgent(target.key) : undefined;
  const selectedSpecialist =
    target.kind === "specialist"
      ? agents.find((agent) => agent.id === target.agentId) ?? null
      : null;
  const selectedMascotKey =
    selectedRuntime?.key ?? (selectedSpecialist ? specialistMascotKey(selectedSpecialist) : "orchestrator");
  const selectedIdentity = findAgent(selectedMascotKey) ?? AGENT_IDENTITIES[0];
  const selectedState: AgentRuntime = selectedRuntime
    ? runtimeStates[selectedRuntime.key]
    : {
        status: busy ? "thinking" : "idle",
        currentAction: busy ? "Thinking" : "Ready to chat",
        lastUpdated: null,
        taskId: activeConversation?.taskId ?? null,
        outputSummary: "",
      };
  const selectedName = selectedRuntime?.name ?? selectedSpecialist?.name ?? selectedIdentity.name;
  const selectedRole =
    selectedRuntime?.role ?? (selectedSpecialist?.description || "Specialist agent");
  const currentObjective = useMemo(() => {
    const messages = activeConversation?.messages ?? [];
    for (let index = messages.length - 1; index >= 0; index -= 1) {
      if (messages[index].role === "user") return messages[index].content;
    }
    return task?.objective ?? "";
  }, [activeConversation, task]);
  const activeMessages = activeConversation?.messages ?? [];
  const sortedConversations = useMemo(
    () =>
      [...conversations].sort((left, right) => right.updatedAt.localeCompare(left.updatedAt)),
    [conversations],
  );
  const filteredConversations = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return sortedConversations
      .filter((conversation) => !needle || conversation.title.toLowerCase().includes(needle))
      .slice(0, 12);
  }, [sortedConversations, query]);
  const team = useMemo(
    () =>
      AGENT_IDENTITIES.map((identity) => ({
        ...identity,
        ...runtimeStates[identity.key],
      })).sort((left, right) => STATUS_RANK[left.status] - STATUS_RANK[right.status]),
    [runtimeStates],
  );
  const workingCount = team.filter((agent) => isActiveStatus(agent.status)).length;
  const activeRuntimeKey = latestActiveAgent(runtimeStates);
  const orchestratorState = runtimeStates.orchestrator;
  const completedStages = stageStates.filter((stage) => stage.status === "completed").length;
  const workflowProgress = Math.round((completedStages / stageStates.length) * 100);
  const campaignId =
    typeof task?.output?.campaign_id === "string" ? task.output.campaign_id : undefined;
  const simulated = Boolean(task?.research?.simulated);
  const isLive = Boolean(task && ["queued", "running"].includes(task.status));
  const recentEvents = useMemo(() => (task ? [...task.events].slice(-5).reverse() : []), [task]);
  const showWorklog = Boolean(task && (!activeConversation || activeConversation.taskId === task.id));
  const demoMode = !llmConfigured && agents.length > 0 && agents.every((agent) => agent.provider === "demo");

  useEffect(() => {
    const node = logRef.current;
    if (!node) return;
    node.scrollTo({ top: node.scrollHeight, behavior: "smooth" });
  }, [activeConversationId, activeMessages.length, task?.status, task?.events.length, busy]);

  function startNewConversation() {
    setActiveConversationId(null);
    setDraftTarget({ kind: "runtime", key: "orchestrator" });
    setInput("");
    setError("");
    setSidebarOpen(false);
    setContextOpen(false);
  }

  function selectRuntime(key: string) {
    setActiveConversationId(null);
    setDraftTarget({ kind: "runtime", key });
    setInput("");
    setError("");
    setSidebarOpen(false);
    setContextOpen(false);
  }

  function selectSpecialist(agent: Agent) {
    setActiveConversationId(null);
    setDraftTarget({ kind: "specialist", agentId: agent.id });
    setInput("");
    setError("");
    setSidebarOpen(false);
    setContextOpen(false);
  }

  async function loadTask(id: string) {
    setError("");
    try {
      const next = await apiFetch<Task>(`/api/tasks/${id}`);
      setTask(next);
      setTaskId(["queued", "running"].includes(next.status) ? next.id : null);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not load that run");
    }
  }

  function openConversation(conversation: LocalConversation) {
    setActiveConversationId(conversation.id);
    setDraftTarget(conversation.target);
    setInput("");
    setError("");
    setSidebarOpen(false);
    setContextOpen(false);
    if (conversation.taskId) void loadTask(conversation.taskId);
  }

  function replaceConversation(next: LocalConversation) {
    setConversations((current) =>
      current.map((conversation) => (conversation.id === next.id ? next : conversation)),
    );
  }

  async function sendMessage(event: FormEvent) {
    event.preventDefault();
    const text = input.trim();
    if (!text || busy) return;
    if (!brandId) {
      setError("Select a brand before briefing the team.");
      return;
    }

    setInput("");
    setError("");
    setBusy(true);

    const existing = activeConversation;
    const base = existing ?? createConversation(target, text);
    const userMessage = makeMessage("user", text);
    const withUser: LocalConversation = {
      ...base,
      title: base.messages.length === 0 ? titleFromMessage(text) : base.title,
      messages: [...base.messages, userMessage],
      updatedAt: new Date().toISOString(),
    };

    setConversations((current) => {
      const rest = current.filter((conversation) => conversation.id !== withUser.id);
      return [withUser, ...rest].slice(0, 24);
    });
    setActiveConversationId(withUser.id);

    try {
      if (target.kind === "specialist") {
        const specialist = agents.find((agent) => agent.id === target.agentId);
        if (!specialist) throw new Error("That specialist is no longer available.");
        const reply = await apiFetch<AgentReply>(`/api/agents/${specialist.id}/chat`, {
          method: "POST",
          body: JSON.stringify({
            message: text,
            conversation_id: withUser.backendConversationId,
            brand_id: brandId,
          }),
        });
        const mascotKey = specialistMascotKey(specialist);
        const identity = findAgent(mascotKey) ?? AGENT_IDENTITIES[0];
        const assistant = makeMessage("assistant", reply.message.content, {
          speaker: specialist.name,
          mascotKey,
          family: identity.family,
          toolCalls: reply.message.tool_calls,
        });
        replaceConversation({
          ...withUser,
          backendConversationId: reply.conversation_id,
          messages: [...withUser.messages, assistant],
          updatedAt: new Date().toISOString(),
        });
      } else {
        const result = await apiFetch<SupervisorResult>("/api/supervisor/message", {
          method: "POST",
          body: JSON.stringify({ brand_id: brandId, message: text }),
        });
        if (result.mode === "agent") {
          const mascotKey = specialistMascotKey(result.agent);
          const identity = findAgent(mascotKey) ?? AGENT_IDENTITIES[0];
          const assistant = makeMessage("assistant", result.reply.message.content, {
            speaker: result.agent.name,
            mascotKey,
            family: identity.family,
            toolCalls: result.reply.message.tool_calls,
          });
          replaceConversation({
            ...withUser,
            messages: [...withUser.messages, assistant],
            updatedAt: new Date().toISOString(),
          });
        } else {
          const system = makeMessage(
            "system",
            "Workflow started. The team is working through the real campaign pipeline.",
            { taskId: result.task_id },
          );
          replaceConversation({
            ...withUser,
            taskId: result.task_id,
            messages: [...withUser.messages, system],
            updatedAt: new Date().toISOString(),
          });
          setTaskId(result.task_id);
        }
      }
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.detail
          : err instanceof Error
            ? err.message
            : "Could not reach the agent",
      );
      const system = makeMessage(
        "system",
        "The request did not complete. Check the error and try again.",
      );
      setConversations((current) =>
        current.map((conversation) =>
          conversation.id === withUser.id
            ? {
                ...conversation,
                messages: [...conversation.messages, system],
                updatedAt: new Date().toISOString(),
              }
            : conversation,
        ),
      );
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    logout();
    navigate("/login");
  }

  return (
    <div className="agent-workspace">
      {(sidebarOpen || contextOpen) && (
        <button
          type="button"
          className="aw-overlay"
          aria-label="Close panels"
          onClick={() => {
            setSidebarOpen(false);
            setContextOpen(false);
          }}
        />
      )}

      <aside className={`aw-sidebar${sidebarOpen ? " is-open" : ""}`}>
        <div className="aw-brand-row">
          <div className="aw-brand">
            <BrandLogo size={32} />
            <div>
              <div className="aw-brand-name">Growth OS</div>
              <div className="aw-brand-sub">{brand?.name ?? "Agent workspace"}</div>
            </div>
          </div>
          <button
            type="button"
            className="aw-icon-button aw-side-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <Icon name="x" />
          </button>
        </div>

        <button type="button" className="aw-new-chat" onClick={startNewConversation}>
          <Icon name="plus" />
          New conversation
        </button>

        <label className="aw-search">
          <Icon name="search" />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search conversations"
            aria-label="Search conversations"
          />
        </label>

        <section className="aw-side-section">
          <div className="aw-side-label">
            <span>Conversations</span>
            <span>{conversations.length}</span>
          </div>
          <div className="aw-history-list">
            {filteredConversations.length > 0 ? (
              filteredConversations.map((conversation) => (
                <button
                  type="button"
                  className={`aw-history-item${
                    conversation.id === activeConversationId ? " is-active" : ""
                  }`}
                  key={conversation.id}
                  onClick={() => openConversation(conversation)}
                >
                  <span className="aw-history-title">{conversation.title}</span>
                  <span className="aw-history-meta">
                    {targetName(conversation.target, agents)} · {timeAgo(conversation.updatedAt)}
                  </span>
                </button>
              ))
            ) : (
              <div className="aw-side-empty">
                {conversations.length > 0 ? "No matching conversations" : "No conversations yet"}
              </div>
            )}
          </div>
        </section>

        <section className="aw-side-section">
          <div className="aw-side-label">
            <span>Team</span>
            <span>{workingCount} active</span>
          </div>
          <div className="aw-agent-list">
            {team.map((agent) => (
              <button
                type="button"
                className={`aw-agent-row${
                  targetIsSelected(target, "runtime", agent.key) ? " is-active" : ""
                }${agent.key === activeRuntimeKey ? " is-focus" : ""}`}
                key={agent.key}
                onClick={() => selectRuntime(agent.key)}
              >
                <AgentMascot
                  agentKey={agent.key}
                  family={agent.family}
                  status={agent.status}
                  size={38}
                />
                <span className="aw-agent-copy">
                  <span className="aw-agent-name">{agent.name}</span>
                  <span className="aw-agent-action">{agent.currentAction}</span>
                </span>
                <span
                  className={`aw-status-dot aw-status-${statusClass(agent.status)}`}
                  title={STATUS_LABELS[agent.status]}
                />
              </button>
            ))}
          </div>
        </section>

        {agents.length > 0 && (
          <section className="aw-side-section">
            <div className="aw-side-label">
              <span>Specialists</span>
              <Link to="/agents/manage">Manage</Link>
            </div>
            <div className="aw-agent-list">
              {agents.map((agent) => {
                const mascotKey = specialistMascotKey(agent);
                const identity = findAgent(mascotKey) ?? AGENT_IDENTITIES[0];
                const status: AgentStatus =
                  target.kind === "specialist" && target.agentId === agent.id && busy
                    ? "thinking"
                    : "idle";
                return (
                  <button
                    type="button"
                    className={`aw-agent-row${
                      targetIsSelected(target, "specialist", agent.id) ? " is-active" : ""
                    }`}
                    key={agent.id}
                    onClick={() => selectSpecialist(agent)}
                  >
                    <AgentMascot
                      agentKey={mascotKey}
                      family={identity.family}
                      status={status}
                      size={34}
                    />
                    <span className="aw-agent-copy">
                      <span className="aw-agent-name">{agent.name}</span>
                      <span className="aw-agent-action">
                        {agent.description || "Specialist agent"}
                      </span>
                    </span>
                    <span className={`aw-status-dot aw-status-${statusClass(status)}`} />
                  </button>
                );
              })}
            </div>
          </section>
        )}

        <nav className="aw-nav" aria-label="Workspace navigation">
          <Link className="aw-nav-link" to="/">
            <Icon name="command" />
            Command Center
          </Link>
          <Link className="aw-nav-link" to="/leads">
            <Icon name="user" />
            Leads
          </Link>
          <Link className="aw-nav-link" to="/dashboard">
            <Icon name="activity" />
            Analytics
          </Link>
          <Link className="aw-nav-link" to="/integrations">
            <Icon name="settings" />
            Integrations
          </Link>
        </nav>

        <div className="aw-side-foot">
          <div className="aw-user">
            <div className="aw-user-avatar">{user?.email?.[0]?.toUpperCase() ?? "D"}</div>
            <div className="aw-user-meta">
              <div className="aw-user-email">{user?.email}</div>
              <div className="aw-user-role">{user?.role ?? "member"}</div>
            </div>
          </div>
          <button type="button" className="aw-signout" onClick={signOut}>
            <Icon name="logout" />
            Sign out
          </button>
        </div>
      </aside>

      <main className="aw-main">
        <header className="aw-main-head">
          <div className="aw-head-left">
            <button
              type="button"
              className="aw-icon-button aw-mobile-only"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Icon name="menu" />
            </button>
            <div className="aw-title-group">
              <div className="aw-eyebrow">Agent workspace</div>
              <h1 className="aw-title">{selectedName}</h1>
            </div>
          </div>
          <div className="aw-head-actions">
            <label className="aw-brand-select">
              <span>Workspace</span>
              <select value={brandId} onChange={(event) => setBrandId(event.target.value)}>
                {brands.length === 0 && <option value="">No brand</option>}
                {brands.map((row) => (
                  <option key={row.id} value={row.id}>
                    {row.name}
                  </option>
                ))}
              </select>
            </label>
            <span className={`aw-status-pill aw-status-pill-${statusClass(selectedState.status)}`}>
              <span className={`aw-status-dot aw-status-${statusClass(selectedState.status)}`} />
              {STATUS_LABELS[selectedState.status]}
            </span>
            <button
              type="button"
              className="aw-icon-button aw-context-toggle"
              onClick={() => setContextOpen(true)}
              aria-label="Open run context"
            >
              <Icon name="panel" />
            </button>
          </div>
        </header>

        <div className="aw-scroll" ref={logRef}>
          {!activeConversation ? (
            <section className="aw-hero">
              <div className="aw-hero-glow" />
              {loading ? (
                <div className="aw-hero-loading">
                  <span className="aw-spinner" />
                  <p>Loading workspace...</p>
                </div>
              ) : (
                <>
                  <div className="aw-hero-mascot">
                    <AgentMascot
                      agentKey={selectedMascotKey}
                      family={selectedIdentity.family}
                      status="idle"
                      variant="hero"
                    />
                  </div>
                  <div className="aw-hero-copy">
                    <div className="aw-hero-kicker">
                      <span className="aw-live-dot" />
                      Orchestrator online
                      <span className="aw-mini-badge">{demoMode ? "Demo LLM" : "NVIDIA Build LLM"}</span>
                    </div>
                    <h2>What should we ship next?</h2>
                    <p>
                      Give the team one clear objective. The orchestrator will route research,
                      strategy, creative, video, and campaign work, then show real status as each
                      stage lands.
                    </p>
                  </div>
                  <div className="aw-prompts">
                    {AGENT_IDENTITIES.slice(1, 5).map((agent) => (
                      <button
                        type="button"
                        className="aw-prompt"
                        key={agent.key}
                        onClick={() => {
                          selectRuntime(agent.key);
                          setInput(agent.prompt);
                        }}
                      >
                        <span className="aw-prompt-icon">
                          <Icon name="spark" />
                        </span>
                        <span>
                          <strong>{agent.name}</strong>
                          <span>{agent.prompt}</span>
                        </span>
                        <Icon name="arrow-up-right" />
                      </button>
                    ))}
                  </div>
                  <div className="aw-hero-foot">
                    <span>
                      <Icon name="check" /> Real workflow status
                    </span>
                    <span>
                      <Icon name="clock" /> Live task events
                    </span>
                    <span>
                      <Icon name="alert" /> No fabricated progress
                    </span>
                  </div>
                </>
              )}
            </section>
          ) : (
            <section className="aw-conversation">
              <div className="aw-conversation-head">
                <AgentMascot
                  agentKey={selectedMascotKey}
                  family={selectedIdentity.family}
                  status={selectedState.status}
                  size={56}
                />
                <div className="aw-conversation-title">
                  <h2>{selectedName}</h2>
                  <p>{selectedRole}</p>
                </div>
                <span
                  className={`aw-status-pill aw-status-pill-${statusClass(selectedState.status)}`}
                >
                  <span
                    className={`aw-status-dot aw-status-${statusClass(selectedState.status)}`}
                  />
                  {STATUS_LABELS[selectedState.status]}
                </span>
              </div>

              <div className="aw-messages">
                {activeMessages.map((message) =>
                  message.role === "system" ? (
                    <div className="aw-system-note" key={message.id}>
                      <Icon name="zap" />
                      <span>{message.content}</span>
                      <time>{formatTime(message.createdAt)}</time>
                    </div>
                  ) : (
                    <div
                      className={`aw-message aw-message-${message.role}`}
                      key={message.id}
                    >
                      <div className="aw-message-avatar">
                        {message.role === "user" ? (
                          <span className="aw-user-avatar">
                            {user?.email?.[0]?.toUpperCase() ?? "Y"}
                          </span>
                        ) : (
                          <AgentMascot
                            agentKey={message.mascotKey ?? selectedMascotKey}
                            family={message.family ?? selectedIdentity.family}
                            status="idle"
                            size={32}
                          />
                        )}
                      </div>
                      <div className="aw-message-body">
                        <div className="aw-message-head">
                          <strong>
                            {message.role === "user" ? "You" : message.speaker ?? selectedName}
                          </strong>
                          <time>{formatTime(message.createdAt)}</time>
                        </div>
                        <div className="aw-message-content">
                          <FormattedMessage content={message.content} />
                        </div>
                        {message.toolCalls && message.toolCalls.length > 0 && (
                          <div className="aw-tool-chips">
                            {message.toolCalls.map((call) => (
                              <span className="aw-tool-chip" key={`${call.name}-${call.summary}`}>
                                {call.name}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ),
                )}
                {busy && (
                  <div className="aw-thinking">
                    <span className="aw-thinking-dots">
                      <span />
                      <span />
                      <span />
                    </span>
                    <span>
                      {target.kind === "specialist"
                        ? `${selectedName} is thinking`
                        : "Orchestrator is routing the work"}
                    </span>
                  </div>
                )}
              </div>

              {showWorklog && task && (
                <div className="aw-worklog" aria-live="polite">
                  <div className="aw-worklog-head">
                    <div className="aw-worklog-title">
                      <span className={`aw-live-dot${isLive ? " is-live" : ""}`} />
                      <strong>{isLive ? "Live run" : "Latest run"}</strong>
                      <span className="aw-mini-badge">{task.status}</span>
                      {simulated && <span className="aw-mini-badge is-warm">Simulated data</span>}
                    </div>
                    <span className="aw-muted-text">{task.events.length} events</span>
                  </div>
                  <p className="aw-worklog-objective">{task.objective}</p>
                  <div className="aw-stage-chips">
                    {stageStates.map((stage) => (
                      <span
                        className={`aw-stage-chip aw-stage-chip-${statusClass(stage.status)}`}
                        key={stage.key}
                        title={stage.detail}
                      >
                        <span />
                        {stage.label}
                      </span>
                    ))}
                  </div>
                  <div className="aw-event-list">
                    {task.events.slice(-5).map((event) => (
                      <div className="aw-event" key={event.id}>
                        <time>{formatTime(event.created_at)}</time>
                        <p>{event.message}</p>
                      </div>
                    ))}
                    {task.events.length === 0 && (
                      <p className="aw-muted-text">Waiting for the first event...</p>
                    )}
                  </div>
                  {campaignId && (
                    <Link className="aw-worklog-link" to={`/campaigns/${campaignId}`}>
                      Open campaign review
                      <Icon name="arrow-up-right" />
                    </Link>
                  )}
                </div>
              )}
            </section>
          )}
        </div>

        <form className="aw-composer" onSubmit={sendMessage}>
          {error && <div className="aw-error">{error}</div>}
          <div className="aw-composer-box">
            <textarea
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  event.currentTarget.form?.requestSubmit();
                }
              }}
              placeholder={
                target.kind === "specialist"
                  ? `Message ${selectedName}...`
                  : "Give the team an objective..."
              }
              rows={3}
              aria-label="Message"
            />
            <div className="aw-composer-actions">
              <div className="aw-composer-tools">
                <button
                  type="button"
                  className="aw-soft-button"
                  onClick={() => setInput((value) => (value.endsWith("@") ? value : `${value}@`))}
                >
                  @ Mention
                </button>
                <button
                  type="button"
                  className="aw-icon-button"
                  disabled
                  title="Attachments need a backend upload endpoint"
                  aria-label="Attach a file"
                >
                  <Icon name="paperclip" />
                </button>
                <span className="aw-model">{demoMode ? "Demo LLM" : "NVIDIA Build LLM"}</span>
              </div>
              <button
                type="submit"
                className="aw-send"
                disabled={busy || !input.trim() || !brandId}
              >
                {busy ? "Working" : "Send"}
                <Icon name="send" />
              </button>
            </div>
          </div>
          <div className="aw-composer-hint">
            <span>
              {target.kind === "specialist"
                ? "Direct specialist chat uses the existing agent API."
                : "Runtime roles start the campaign workflow. Use @Name to chat with a specialist."}
            </span>
            <span>{brand?.name ?? "No brand selected"}</span>
          </div>
        </form>
      </main>

      <aside className={`aw-context${contextOpen ? " is-open" : ""}`}>
        <div className="aw-context-head">
          <div>
            <div className="aw-eyebrow">Run context</div>
            <h2>Live workspace</h2>
          </div>
          <button
            type="button"
            className="aw-icon-button aw-context-close"
            onClick={() => setContextOpen(false)}
            aria-label="Close run context"
          >
            <Icon name="x" />
          </button>
        </div>

        <section className="aw-context-card">
          <div className="aw-card-label">Current objective</div>
          <p className={currentObjective ? "aw-objective" : "aw-objective is-empty"}>
            {currentObjective || "No objective yet. Start a conversation to brief the team."}
          </p>
          <div className="aw-context-row">
            <span>Brand</span>
            <strong>{brand?.name ?? "Not selected"}</strong>
          </div>
          <div className="aw-context-row">
            <span>Task</span>
            <strong>{task ? task.status : "No run yet"}</strong>
          </div>
        </section>

        <section className="aw-context-card aw-orchestrator-card">
          <div className="aw-card-head">
            <span>Orchestrator</span>
            <span
              className={`aw-status-pill aw-status-pill-${statusClass(orchestratorState.status)}`}
            >
              <span
                className={`aw-status-dot aw-status-${statusClass(orchestratorState.status)}`}
              />
              {STATUS_LABELS[orchestratorState.status]}
            </span>
          </div>
          <div className="aw-orchestrator-body">
            <AgentMascot
              agentKey="orchestrator"
              family="poses"
              status={orchestratorState.status}
              size={58}
            />
            <div>
              <strong>{orchestratorState.currentAction}</strong>
              <p>
                {orchestratorState.outputSummary ||
                  "The orchestrator is ready to route the next objective."}
              </p>
            </div>
          </div>
        </section>

        <section className="aw-context-card">
          <div className="aw-card-head">
            <span>Workflow</span>
            <span>
              {completedStages}/{stageStates.length} stages
            </span>
          </div>
          <div className="aw-progress-track">
            <div className="aw-progress-fill" style={{ width: `${workflowProgress}%` }} />
          </div>
          <div className="aw-stage-list">
            {stageStates.map((stage) => (
              <div className="aw-stage-row" key={stage.key}>
                <span
                  className={`aw-stage-dot aw-stage-dot-${statusClass(stage.status)}`}
                />
                <div>
                  <strong>{stage.label}</strong>
                  <span>{stage.detail}</span>
                </div>
                <span className={`aw-stage-state aw-stage-state-${statusClass(stage.status)}`}>
                  {STATUS_LABELS[stage.status]}
                </span>
              </div>
            ))}
          </div>
        </section>

        <section className="aw-context-card">
          <div className="aw-card-head">
            <span>Team</span>
            <span>{workingCount} active</span>
          </div>
          <div className="aw-context-team">
            {team.map((agent) => (
              <button
                type="button"
                className="aw-context-agent"
                key={agent.key}
                onClick={() => selectRuntime(agent.key)}
              >
                <span
                  className={`aw-status-dot aw-status-${statusClass(agent.status)}`}
                />
                <span>{agent.name}</span>
                <span className="aw-context-agent-state">{STATUS_LABELS[agent.status]}</span>
              </button>
            ))}
          </div>
        </section>

        <section className="aw-context-card">
          <div className="aw-card-head">
            <span>Pending approvals</span>
            {campaignId && <span className="aw-mini-badge is-warm">1</span>}
          </div>
          {campaignId ? (
            <div className="aw-approval">
              <p>Campaign draft ready for review.</p>
              <Link className="aw-approval-link" to={`/campaigns/${campaignId}`}>
                Review campaign
                <Icon name="arrow-up-right" />
              </Link>
            </div>
          ) : (
            <p className="aw-muted-text">No approvals pending.</p>
          )}
        </section>

        <section className="aw-context-card">
          <div className="aw-card-label">Latest activity</div>
          <div className="aw-activity-list">
            {recentEvents.map((event) => (
              <div className="aw-activity" key={event.id}>
                <span className="aw-activity-dot" />
                <div>
                  <p>{event.message}</p>
                  <time>{formatTime(event.created_at)}</time>
                </div>
              </div>
            ))}
            {recentEvents.length === 0 && (
              <p className="aw-muted-text">No task activity yet.</p>
            )}
          </div>
        </section>

        <section className="aw-context-card">
          <div className="aw-card-label">Business context</div>
          <div className="aw-context-row">
            <span>Website</span>
            <strong>{brand?.website_url || "Not set"}</strong>
          </div>
          <div className="aw-context-row">
            <span>Industry</span>
            <strong>{brand?.industry || "Not set"}</strong>
          </div>
          <div className="aw-context-row">
            <span>Data</span>
            <strong>{simulated ? "Simulated fallback" : "Workspace data"}</strong>
          </div>
        </section>
      </aside>
    </div>
  );
}

type IconName =
  | "plus"
  | "search"
  | "send"
  | "panel"
  | "menu"
  | "x"
  | "arrow-up-right"
  | "spark"
  | "clock"
  | "activity"
  | "check"
  | "alert"
  | "paperclip"
  | "settings"
  | "logout"
  | "user"
  | "command"
  | "zap";

function Icon({ name, size = 16 }: { name: IconName; size?: number }) {
  const common = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.7,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
    "aria-hidden": true,
  };

  switch (name) {
    case "plus":
      return (
        <svg {...common}>
          <path d="M12 5v14M5 12h14" />
        </svg>
      );
    case "search":
      return (
        <svg {...common}>
          <circle cx="11" cy="11" r="7" />
          <path d="m20 20-3.5-3.5" />
        </svg>
      );
    case "send":
      return (
        <svg {...common}>
          <path d="M4 12 20 4l-4 16-5-6-7-2Z" />
          <path d="m11 14 4-4" />
        </svg>
      );
    case "panel":
      return (
        <svg {...common}>
          <rect x="3" y="4" width="18" height="16" rx="2" />
          <path d="M15 4v16" />
        </svg>
      );
    case "menu":
      return (
        <svg {...common}>
          <path d="M4 7h16M4 12h16M4 17h16" />
        </svg>
      );
    case "x":
      return (
        <svg {...common}>
          <path d="m6 6 12 12M18 6 6 18" />
        </svg>
      );
    case "arrow-up-right":
      return (
        <svg {...common}>
          <path d="M7 17 17 7M8 7h9v9" />
        </svg>
      );
    case "spark":
      return (
        <svg {...common}>
          <path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3Z" />
        </svg>
      );
    case "clock":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="8" />
          <path d="M12 8v4l3 2" />
        </svg>
      );
    case "activity":
      return (
        <svg {...common}>
          <path d="M3 12h4l2-6 4 12 2-6h6" />
        </svg>
      );
    case "check":
      return (
        <svg {...common}>
          <path d="m5 12 4 4L19 6" />
        </svg>
      );
    case "alert":
      return (
        <svg {...common}>
          <path d="M12 4 3 20h18L12 4Z" />
          <path d="M12 9v5M12 17h.01" />
        </svg>
      );
    case "paperclip":
      return (
        <svg {...common}>
          <path d="m20 11-8.5 8.5a5 5 0 0 1-7-7L13 4a3.5 3.5 0 0 1 5 5l-8.5 8.5a2 2 0 0 1-3-3L15 6" />
        </svg>
      );
    case "settings":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="3" />
          <path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1-2.8 2.8-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.6V21h-4v-.1a1.7 1.7 0 0 0-1-1.6 1.7 1.7 0 0 0-1.9.3l-.1.1L4.2 17l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.6-1H3v-4h.1a1.7 1.7 0 0 0 1.6-1 1.7 1.7 0 0 0-.3-1.9L4.2 7 7 4.2l.1.1a1.7 1.7 0 0 0 1.9.3 1.7 1.7 0 0 0 1-1.6V3h4v.1a1.7 1.7 0 0 0 1 1.6 1.7 1.7 0 0 0 1.9-.3l.1-.1L19.8 7l-.1.1a1.7 1.7 0 0 0-.3 1.9 1.7 1.7 0 0 0 1.6 1h.1v4H21a1.7 1.7 0 0 0-1.6 1Z" />
        </svg>
      );
    case "logout":
      return (
        <svg {...common}>
          <path d="M10 17l5-5-5-5M15 12H4" />
          <path d="M14 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4" />
        </svg>
      );
    case "user":
      return (
        <svg {...common}>
          <circle cx="12" cy="8" r="3.5" />
          <path d="M5 20a7 7 0 0 1 14 0" />
        </svg>
      );
    case "command":
      return (
        <svg {...common}>
          <path d="M9 6a3 3 0 1 0-3 3h3V6ZM15 6a3 3 0 1 1 3 3h-3V6ZM9 18a3 3 0 1 1-3-3h3v3ZM15 18a3 3 0 1 0 3-3h-3v3ZM9 9h6v6H9V9Z" />
        </svg>
      );
    case "zap":
      return (
        <svg {...common}>
          <path d="m13 3-8 11h6l-1 7 8-11h-6l1-7Z" />
        </svg>
      );
  }
}
