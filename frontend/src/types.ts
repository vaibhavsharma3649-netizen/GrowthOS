export interface User {
  id: string;
  org_id: string;
  workspace_id: string;
  email: string;
  role: string;
  created_at: string;
}

export interface Workspace {
  id: string;
  org_id: string;
  name: string;
  created_at: string;
}

export interface Brand {
  id: string;
  workspace_id: string;
  name: string;
  website_url: string;
  industry: string;
  brand_voice: string;
  positioning: string;
  created_at: string;
}

export interface Source {
  url: string;
  title: string;
  fetched_at?: string;
  excerpt?: string;
  kind: string;
}

export interface Concept {
  name: string;
  angle: string;
  copy_direction?: string;
  hypothesis?: string;
}

export interface Strategy {
  audiences: string[];
  messaging: string[];
  platforms: string[];
  kpis: string[];
  budget_split: Record<string, number>;
  concepts: Concept[];
  experiments: string[];
  simulated: boolean;
}

export interface Creative {
  id: string;
  campaign_id: string;
  kind: "copy" | "image" | "script";
  variant_label: string;
  headline: string;
  body: string;
  cta: string;
  image_url: string;
  prompt: string;
  provider: string;
  is_simulated: boolean;
  created_at: string;
}

export interface Campaign {
  id: string;
  org_id: string;
  workspace_id: string;
  brand_id: string;
  research_id: string | null;
  name: string;
  objective: string;
  status: string;
  simulated: boolean;
  sources: Source[];
  created_at: string;
  approved_at: string | null;
  approved_by: string | null;
}

export interface Research {
  id: string;
  business_name: string;
  positioning: string;
  industry: string;
  icp: string;
  competitors: { name: string; positioning: string; evidence: string; confidence: number }[];
  audiences: { name: string; pain_points: string[]; motivations: string[] }[];
  trends: { title: string; summary: string; source_url: string }[];
  opportunities: string[];
  sources: Source[];
  simulated: boolean;
}

export interface CampaignDetail {
  campaign: Campaign;
  strategy: Strategy;
  research: Research | null;
  creatives: Creative[];
  approvals: { id: string; decision: string; comment: string; created_at: string }[];
}

export interface TaskEvent {
  id: string;
  seq: number;
  type: string;
  message: string;
  payload: Record<string, unknown>;
  created_at: string;
}

export interface Task {
  id: string;
  brand_id: string;
  kind: string;
  status: string;
  objective: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  error: string;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
  events: TaskEvent[];
  research: Research | null;
}

export interface Agent {
  id: string;
  name: string;
  slug: string;
  description: string;
  system_prompt: string;
  tools: string[];
  output_kind: string;
  provider: string;
  model: string;
  is_builtin: boolean;
  is_enabled: boolean;
  created_at: string;
}

export interface AgentReply {
  conversation_id: string;
  message: {
    id: string;
    role: string;
    content: string;
    tool_calls: { name: string; summary: string }[];
    citations: { url: string; title: string }[];
    created_at: string;
  };
}

export interface Lead {
  id: string;
  brand_id: string;
  campaign_id: string | null;
  name: string;
  email: string;
  company: string;
  phone: string;
  source: string;
  stage: string;
  score: number;
  reasons: { code: string; label: string; direction: string; impact: number }[];
  notes: string;
  manual_override: boolean;
  feedback: string;
  created_at: string;
  updated_at: string;
}

export interface PublicBrand {
  id: string;
  name: string;
  industry: string;
  website_url: string;
  variant: "A" | "B";
  analytics?: { variants: Record<string, { visitors: number; submissions: number; conversion_rate: number; enough_data: boolean }>; next_test: string };
}

export interface Dashboard {
  totals: {
    impressions: number;
    clicks: number;
    spend: number;
    ctr: number;
    leads: number;
    qualified_leads: number;
    meetings: number;
    conversions: number;
    revenue: number;
  };
  campaigns: {
    id: string;
    name: string;
    status: string;
    impressions: number;
    clicks: number;
    spend: number;
    leads: number;
    ctr: number;
  }[];
  leads_by_stage: Record<string, number>;
  score_buckets: Record<string, number>;
  latest_metric_at: string | null;
  simulated: boolean;
}

export interface ActivityItem {
  action: string;
  entity_type: string;
  entity_id: string;
  meta: Record<string, unknown>;
  user_email: string | null;
  created_at: string;
}

export interface ImportResult {
  imported: number;
  duplicates: number;
  errors: { row: number; message: string }[];
}

export interface IntegrationStatus {
  provider: string;
  label: string;
  description: string;
  required: boolean;
  required_fields: string[];
  optional_fields: string[];
  docs_url: string;
  configured: boolean;
  is_connected: boolean;
  status: string;
  details: Record<string, string>;
  last_error: string;
  updated_at: string | null;
}

export interface IntegrationsResponse {
  items: IntegrationStatus[];
  onboarding_required: boolean;
  required_ready: boolean;
}

export interface DiscoveryLead {
  external_id: string;
  name: string;
  company: string;
  email: string;
  phone: string;
  source: string;
  score: number;
  reasons: { code: string; label: string; direction: string; impact: number }[];
  tier: string;
  confidence: string;
  why: string;
  opener: string;
  website: string;
  city: string;
  state: string;
  address: string;
  category: string;
  email_status: string;
  qualified: string;
}

export interface DiscoveryResult {
  ok: boolean;
  sample: boolean;
  market: string;
  lead_type: string;
  lead_type_label: string;
  stats: Record<string, number>;
  files: Record<string, string>;
  leads: DiscoveryLead[];
  leads_total: number;
  leads_available: number;
  notice: string;
}

export interface DiscoveryOptions {
  lead_types: { key: string; label: string; description: string; default: boolean }[];
  default: string;
  business_type_examples: string[];
}

export interface IntegrationTestResult {
  ok: boolean;
  status: string;
  message: string;
}
