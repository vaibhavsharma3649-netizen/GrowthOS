import type { Agent, Task } from "./types";

export type AgentStatus =
  | "idle"
  | "thinking"
  | "working"
  | "waiting"
  | "approval_required"
  | "completed"
  | "failed";

export type MascotFamily = "poses" | "expressions" | "glossy" | "neon";

export interface AgentIdentity {
  key: string;
  name: string;
  role: string;
  family: MascotFamily;
  accent: string;
  description: string;
  tools: string[];
  prompt: string;
}

export interface AgentRuntime {
  status: AgentStatus;
  currentAction: string;
  lastUpdated: string | null;
  taskId: string | null;
  outputSummary: string;
}

export type AgentView = AgentIdentity & AgentRuntime;

export type ConversationTarget =
  | { kind: "runtime"; key: string }
  | { kind: "specialist"; agentId: string };

export interface WorkflowStage {
  key: string;
  label: string;
  agentKey: string;
}

export interface WorkflowStageState extends WorkflowStage {
  status: AgentStatus;
  detail: string;
}

export const AGENT_IDENTITIES: AgentIdentity[] = [
  {
    key: "orchestrator",
    name: "Orchestrator",
    role: "Coordinates the team",
    family: "poses",
    accent: "#6366F1",
    description: "Routes work across the team and keeps the objective on track.",
    tools: ["supervisor", "workflow"],
    prompt: "Let's build a demand-gen campaign that converts mid-market SaaS buyers.",
  },
  {
    key: "research",
    name: "Research Agent",
    role: "Market intelligence",
    family: "neon",
    accent: "#0891B2",
    description: "Finds market context, competitors, audiences, and evidence.",
    tools: ["web_research", "brand_context"],
    prompt: "Research the market and find the strongest openings for our positioning.",
  },
  {
    key: "strategy",
    name: "Strategy Agent",
    role: "Positioning and plans",
    family: "glossy",
    accent: "#4F46E5",
    description: "Turns evidence into messaging, concepts, and an execution plan.",
    tools: ["brand_context", "campaign_data"],
    prompt: "Turn the research into a sharp campaign strategy for finance leaders.",
  },
  {
    key: "campaign",
    name: "Campaign Agent",
    role: "Campaign delivery",
    family: "poses",
    accent: "#D97706",
    description: "Assembles the campaign draft and prepares it for review.",
    tools: ["campaign_data", "calculator"],
    prompt: "Package the campaign and prepare the draft for review.",
  },
  {
    key: "creative",
    name: "Creative Agent",
    role: "Copy and concepts",
    family: "expressions",
    accent: "#DB2777",
    description: "Writes copy variants and generates campaign visuals.",
    tools: ["brand_context", "campaign_data"],
    prompt: "Write three copy variants with a clear, confident voice.",
  },
  {
    key: "video",
    name: "Video Agent",
    role: "Scripts and storyboards",
    family: "expressions",
    accent: "#2563EB",
    description: "Writes short-form video scripts from the strategy.",
    tools: ["campaign_data", "brand_context"],
    prompt: "Write a 30-second reel script that makes the offer feel tangible.",
  },
  {
    key: "leadgen",
    name: "Lead Generation Agent",
    role: "Pipeline and discovery",
    family: "glossy",
    accent: "#0F9F8F",
    description: "Finds and scores new accounts that fit the ideal customer profile.",
    tools: ["lead_data", "web_research"],
    prompt: "Find qualified accounts that match our best-fit customer profile.",
  },
  {
    key: "linkedin",
    name: "LinkedIn Agent",
    role: "Social distribution",
    family: "expressions",
    accent: "#0284C7",
    description: "Adapts the campaign for LinkedIn distribution and engagement.",
    tools: ["brand_context", "campaign_data"],
    prompt: "Turn this campaign into a LinkedIn post sequence for decision makers.",
  },
  {
    key: "calendar",
    name: "Calendar Agent",
    role: "Meetings and follow-up",
    family: "neon",
    accent: "#EA580C",
    description: "Keeps meetings, follow-ups, and next actions visible.",
    tools: ["calendar", "campaign_data"],
    prompt: "Find time for the follow-up and prepare a concise meeting agenda.",
  },
  {
    key: "analytics",
    name: "Analytics Agent",
    role: "Performance analysis",
    family: "glossy",
    accent: "#7C3AED",
    description: "Tracks performance and turns results into the next decision.",
    tools: ["campaign_data", "calculator"],
    prompt: "Review campaign performance and tell us what to double down on.",
  },
];

export const WORKFLOW_STAGES: WorkflowStage[] = [
  { key: "research", label: "Research", agentKey: "research" },
  { key: "strategy", label: "Strategy", agentKey: "strategy" },
  { key: "copy", label: "Copy", agentKey: "creative" },
  { key: "video", label: "Video", agentKey: "video" },
  { key: "visuals", label: "Visuals", agentKey: "creative" },
  { key: "review", label: "Review", agentKey: "campaign" },
];

export const STATUS_LABELS: Record<AgentStatus, string> = {
  idle: "Idle",
  thinking: "Thinking",
  working: "Working",
  waiting: "Waiting",
  approval_required: "Approval needed",
  completed: "Completed",
  failed: "Failed",
};

export function statusClass(status: AgentStatus): string {
  return status.replace(/_/g, "-");
}

const ACTIVE_STATUSES: AgentStatus[] = ["working", "thinking", "waiting"];

export function isActiveStatus(status: AgentStatus): boolean {
  return ACTIVE_STATUSES.includes(status);
}

export function findAgent(key: string): AgentIdentity | undefined {
  return AGENT_IDENTITIES.find((agent) => agent.key === key);
}

export function specialistMascotKey(agent: Agent): string {
  const value = `${agent.name} ${agent.slug} ${agent.description}`.toLowerCase();
  if (/(cfo|finance|analytics|metric|revenue)/.test(value)) return "analytics";
  if (/(competitor|research|market|intel)/.test(value)) return "research";
  if (/(creative|content|copy|editor)/.test(value)) return "creative";
  if (/(video|script|story)/.test(value)) return "video";
  if (/(strategy|growth|planner)/.test(value)) return "strategy";
  if (/(lead|pipeline|prospect)/.test(value)) return "leadgen";
  if (/(linkedin|social)/.test(value)) return "linkedin";
  if (/(calendar|schedul|meeting)/.test(value)) return "calendar";
  if (/(campaign|marketing|media)/.test(value)) return "campaign";
  return "orchestrator";
}

function emptyRuntime(): AgentRuntime {
  return {
    status: "idle",
    currentAction: "No active task",
    lastUpdated: null,
    taskId: null,
    outputSummary: "",
  };
}

export function deriveAgentStates(task: Task | null): Record<string, AgentRuntime> {
  const states = Object.fromEntries(
    AGENT_IDENTITIES.map((agent) => [agent.key, emptyRuntime()]),
  ) as Record<string, AgentRuntime>;

  if (!task) return states;

  const patch = (key: string, value: Partial<AgentRuntime>) => {
    states[key] = { ...states[key], ...value };
  };
  const at = (iso: string) => iso;

  if (task.status === "queued") {
    patch("orchestrator", {
      status: "waiting",
      currentAction: "Queued for the team",
      lastUpdated: task.created_at,
      taskId: task.id,
    });
    return states;
  }

  let activeStage: string | null = null;
  let imageCount = 0;

  for (const event of task.events) {
    const message = event.message;
    const lower = message.toLowerCase();
    const when = at(event.created_at);

    if (lower.includes("task started")) {
      patch("orchestrator", {
        status: "working",
        currentAction: "Starting workflow",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.startsWith("researching")) {
      activeStage = "research";
      patch("research", {
        status: "working",
        currentAction: message,
        lastUpdated: when,
        taskId: task.id,
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Coordinating research",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("research report ready")) {
      patch("research", {
        status: "completed",
        currentAction: "Research report ready",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Cited research report ready",
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Handing research to strategy",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("building strategy")) {
      activeStage = "strategy";
      patch("strategy", {
        status: "working",
        currentAction: "Building strategy",
        lastUpdated: when,
        taskId: task.id,
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Coordinating strategy",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("strategy ready")) {
      patch("strategy", {
        status: "completed",
        currentAction: "Strategy ready",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Positioning, concepts, and experiments ready",
      });
      continue;
    }

    if (lower.includes("writing copy")) {
      activeStage = "creative";
      patch("creative", {
        status: "working",
        currentAction: "Writing copy",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Drafting three copy variants",
      });
      patch("campaign", {
        status: "working",
        currentAction: "Preparing campaign draft",
        lastUpdated: when,
        taskId: task.id,
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Coordinating creative",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("copy ready")) {
      patch("creative", {
        status: "working",
        currentAction: "Copy complete",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Three copy variants ready",
      });
      continue;
    }

    if (lower.includes("writing video script")) {
      activeStage = "video";
      patch("video", {
        status: "working",
        currentAction: "Writing video script",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Drafting a 30-second reel",
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Coordinating video",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("video script ready")) {
      patch("video", {
        status: "completed",
        currentAction: "Video script ready",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "30-second reel script ready",
      });
      continue;
    }

    if (lower.includes("generating images")) {
      activeStage = "creative";
      patch("creative", {
        status: "working",
        currentAction: "Generating images",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Generating three campaign visuals",
      });
      patch("campaign", {
        status: "working",
        currentAction: "Preparing campaign draft",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.startsWith("image ") && lower.includes(" ready")) {
      imageCount += 1;
      patch("creative", {
        status: imageCount >= 3 ? "completed" : "working",
        currentAction: message,
        lastUpdated: when,
        taskId: task.id,
        outputSummary: `${imageCount} of 3 visuals ready`,
      });
      continue;
    }

    if (lower.includes("campaign draft ready")) {
      patch("campaign", {
        status: "completed",
        currentAction: "Campaign draft ready",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Draft ready for review",
      });
      patch("orchestrator", {
        status: "working",
        currentAction: "Finalizing campaign",
        lastUpdated: when,
        taskId: task.id,
      });
      continue;
    }

    if (lower.includes("task completed")) {
      patch("orchestrator", {
        status: "completed",
        currentAction: "Workflow complete",
        lastUpdated: when,
        taskId: task.id,
        outputSummary: "Campaign draft ready for review",
      });
      if (task.output?.campaign_id) {
        patch("campaign", {
          status: "approval_required",
          currentAction: "Awaiting your review",
          lastUpdated: when,
          taskId: task.id,
          outputSummary: "Campaign draft ready",
        });
      }
      continue;
    }

    if (lower.includes("task failed")) {
      patch("orchestrator", {
        status: "failed",
        currentAction: task.error || message,
        lastUpdated: when,
        taskId: task.id,
      });
      if (activeStage) {
        patch(activeStage, {
          status: "failed",
          currentAction: task.error || "Workflow failed",
          lastUpdated: when,
          taskId: task.id,
        });
      }
      continue;
    }

    if (lower.includes("task cancelled")) {
      patch("orchestrator", {
        status: "waiting",
        currentAction: "Workflow cancelled",
        lastUpdated: when,
        taskId: task.id,
      });
      if (activeStage) {
        patch(activeStage, {
          status: "waiting",
          currentAction: "Cancelled",
          lastUpdated: when,
          taskId: task.id,
        });
      }
    }
  }

  if (task.status === "completed") {
    patch("orchestrator", {
      status: "completed",
      currentAction: "Workflow complete",
      lastUpdated: task.finished_at || task.created_at,
      taskId: task.id,
      outputSummary: "Campaign draft ready for review",
    });
    patch("campaign", {
      status: task.output?.campaign_id ? "approval_required" : "completed",
      currentAction: task.output?.campaign_id ? "Awaiting your review" : "Campaign complete",
      lastUpdated: task.finished_at || task.created_at,
      taskId: task.id,
      outputSummary: "Campaign draft ready",
    });
  } else if (task.status === "failed") {
    patch("orchestrator", {
      status: "failed",
      currentAction: task.error || "Workflow failed",
      lastUpdated: task.finished_at || task.created_at,
      taskId: task.id,
    });
    if (activeStage) {
      patch(activeStage, {
        status: "failed",
        currentAction: task.error || "Workflow failed",
        lastUpdated: task.finished_at || task.created_at,
        taskId: task.id,
      });
    }
  } else if (task.status === "cancelled") {
    patch("orchestrator", {
      status: "waiting",
      currentAction: "Workflow cancelled",
      lastUpdated: task.finished_at || task.created_at,
      taskId: task.id,
    });
  }

  return states;
}

export function deriveWorkflowStages(task: Task | null): WorkflowStageState[] {
  const stages: WorkflowStageState[] = WORKFLOW_STAGES.map((stage) => ({
    ...stage,
    status: "idle",
    detail: "Not started",
  }));

  if (!task) return stages;

  const set = (key: string, status: AgentStatus, detail: string) => {
    const stage = stages.find((row) => row.key === key);
    if (stage) {
      stage.status = status;
      stage.detail = detail;
    }
  };

  const messages = task.events.map((event) => event.message.toLowerCase());
  const has = (text: string) => messages.some((message) => message.includes(text));
  const lastWith = (text: string) => {
    const found = task.events.filter((event) => event.message.toLowerCase().includes(text));
    return found.length ? found[found.length - 1].message : undefined;
  };
  const imageCount = task.events.filter(
    (event) => /^image [abc] ready$/i.test(event.message),
  ).length;

  if (task.status === "queued") {
    stages.forEach((stage) => {
      stage.status = "waiting";
      stage.detail = "Queued";
    });
    return stages;
  }

  if (has("researching")) set("research", "working", lastWith("researching") || "Researching");
  if (has("research report ready")) set("research", "completed", "Research report ready");
  if (has("building strategy")) set("strategy", "working", lastWith("building strategy") || "Building strategy");
  if (has("strategy ready")) set("strategy", "completed", "Strategy ready");
  if (has("writing copy")) set("copy", "working", lastWith("writing copy") || "Writing copy");
  if (has("copy ready")) set("copy", "completed", "Copy ready");
  if (has("writing video script")) set("video", "working", lastWith("writing video script") || "Writing video script");
  if (has("video script ready")) set("video", "completed", "Video script ready");
  if (has("generating images")) {
    set("visuals", imageCount >= 3 ? "completed" : "working", `${imageCount} of 3 visuals ready`);
  }
  if (imageCount >= 3) set("visuals", "completed", "3 visuals ready");
  if (has("campaign draft ready") || task.output?.campaign_id) {
    set("review", "approval_required", "Campaign draft ready for review");
  }

  if (task.status === "completed") {
    if (!has("research report ready")) set("research", "completed", "Complete");
    if (!has("strategy ready")) set("strategy", "completed", "Complete");
    if (!has("copy ready")) set("copy", "completed", "Complete");
    if (!has("video script ready")) set("video", "completed", "Complete");
    if (imageCount < 3) set("visuals", "completed", "Complete");
    if (!task.output?.campaign_id) set("review", "completed", "Complete");
  }

  if (task.status === "failed" || task.status === "cancelled") {
    stages.forEach((stage) => {
      if (stage.status === "working") {
        stage.status = task.status === "failed" ? "failed" : "waiting";
        stage.detail = task.status === "failed" ? task.error || "Workflow failed" : "Cancelled";
      }
    });
  }

  return stages;
}

export function latestActiveAgent(states: Record<string, AgentRuntime>): string | null {
  const priority: AgentStatus[] = [
    "working",
    "thinking",
    "waiting",
    "approval_required",
    "failed",
    "completed",
  ];
  for (const status of priority) {
    const found = AGENT_IDENTITIES.find((agent) => states[agent.key]?.status === status);
    if (found) return found.key;
  }
  return null;
}
