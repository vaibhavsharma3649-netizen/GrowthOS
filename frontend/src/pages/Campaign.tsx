import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import SourceList from "../components/SourceList";
import type { CampaignDetail, Creative } from "../types";

const tabs = ["Strategy", "Creatives", "Sources & Evidence", "Approval"] as const;
type Tab = (typeof tabs)[number];

function providerLabel(provider: string): string {
  if (provider === "pollinations") return "Pollinations";
  if (provider === "svg" || provider === "Local SVG") return "Local SVG";
  return provider || "Demo";
}

function statusTone(status: string) {
  if (status === "approved") return "success" as const;
  if (status === "rejected") return "danger" as const;
  return "info" as const;
}

function CreativeCard({ creative }: { creative: Creative }) {
  const image = creative.kind === "image";
  const script = creative.kind === "script";
  const kindLabel = script ? "Video script" : image ? providerLabel(creative.provider) : "Copy";
  return (
    <article className="creative">
      {image && (
        <img
          src={creative.image_url}
          alt={creative.headline}
          loading="lazy"
          onError={(event) => {
            (event.target as HTMLImageElement).style.opacity = "0.2";
          }}
        />
      )}
      <div className="creative-body">
        <div className="spread">
          <Badge tone="info">Variant {creative.variant_label}</Badge>
          {creative.is_simulated ? (
            <Badge tone="simulated">Simulated</Badge>
          ) : (
            <Badge tone="verified">{providerLabel(creative.provider)}</Badge>
          )}
        </div>
        <div className="creative-headline">{creative.headline}</div>
        <div className={`creative-copy${script ? " script" : ""}`}>{creative.body}</div>
        <div className="creative-foot">
          <span>{creative.cta}</span>
          <span>{kindLabel}</span>
        </div>
      </div>
    </article>
  );
}

export default function Campaign() {
  const { id } = useParams();
  const [detail, setDetail] = useState<CampaignDetail | null>(null);
  const [tab, setTab] = useState<Tab>("Strategy");
  const [comment, setComment] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const body = await apiFetch<CampaignDetail>(`/api/campaigns/${id}`);
      setDetail(body);
      setError("");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not load campaign");
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function decide(decision: "approve" | "reject") {
    if (!id) return;
    setBusy(true);
    setError("");
    try {
      await apiFetch(`/api/campaigns/${id}/${decision}`, {
        method: "POST",
        body: JSON.stringify({ comment }),
      });
      setComment("");
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : `Could not ${decision} campaign`);
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <div className="center-screen">
        <div className="spinner" />
        <p className="muted">Loading campaign…</p>
      </div>
    );
  }

  if (!detail) {
    return (
      <div className="page">
        <div className="error-box">{error || "Campaign not found"}</div>
        <Link className="button ghost" to="/">
          Back to command center
        </Link>
      </div>
    );
  }

  const { campaign, strategy, research, creatives, approvals } = detail;
  const copies = creatives.filter((creative) => creative.kind === "copy");
  const images = creatives.filter((creative) => creative.kind === "image");
  const scripts = creatives.filter((creative) => creative.kind === "script");
  const sources = research?.sources ?? campaign.sources ?? [];
  const canDecide = campaign.status === "draft";

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Campaign review</p>
          <h1>{campaign.name}</h1>
          <p className="muted">{campaign.objective}</p>
        </div>
        <div className="row">
          <Badge tone={statusTone(campaign.status)}>{campaign.status}</Badge>
          {campaign.simulated && <Badge tone="simulated">Simulated campaign</Badge>}
          <Link className="button ghost small" to="/">
            Command center
          </Link>
        </div>
      </header>

      {error && <div className="error-box">{error}</div>}

      <div className="tabs">
        {tabs.map((item) => (
          <button
            key={item}
            className={`tab${tab === item ? " active" : ""}`}
            onClick={() => setTab(item)}
          >
            {item}
          </button>
        ))}
      </div>

      {tab === "Strategy" && (
        <div className="grid two">
          <section className="panel">
            <div className="panel-head">
              <h2>Strategy</h2>
              {strategy.simulated && <Badge tone="simulated">Simulated</Badge>}
            </div>
            <div className="grid" style={{ gap: 14 }}>
              <div>
                <h3>Audiences</h3>
                <div className="tag-list" style={{ marginTop: 6 }}>
                  {strategy.audiences.map((audience) => (
                    <span className="tag" key={audience}>{audience}</span>
                  ))}
                </div>
              </div>
              <div>
                <h3>Messaging</h3>
                <ul className="muted" style={{ margin: "6px 0 0", paddingLeft: 18, lineHeight: 1.7 }}>
                  {strategy.messaging.map((item) => <li key={item}>{item}</li>)}
                </ul>
              </div>
              <div>
                <h3>Platforms & KPIs</h3>
                <div className="tag-list" style={{ marginTop: 6 }}>
                  {strategy.platforms.map((item) => <span className="tag" key={item}>{item}</span>)}
                  {strategy.kpis.map((item) => <span className="tag" key={item}>{item}</span>)}
                </div>
              </div>
              <div>
                <h3>Budget split</h3>
                <div className="bar-list" style={{ marginTop: 8 }}>
                  {Object.entries(strategy.budget_split).map(([name, value]) => (
                    <div className="bar-row" key={name}>
                      <span className="muted">{name}</span>
                      <div className="bar-track">
                        <div className="bar-fill" style={{ width: `${Math.min(100, value)}%` }} />
                      </div>
                      <span>{value}%</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-head">
              <h2>Concepts</h2>
              <Badge tone="info">{strategy.concepts.length} angles</Badge>
            </div>
            <div className="grid" style={{ gap: 10 }}>
              {strategy.concepts.map((concept) => (
                <div className="card" key={concept.name}>
                  <div className="spread">
                    <strong>{concept.name}</strong>
                    <Badge tone="info">Hypothesis</Badge>
                  </div>
                  <p className="muted small" style={{ marginTop: 6, lineHeight: 1.55 }}>
                    {concept.angle}
                  </p>
                  {concept.copy_direction && (
                    <p className="small" style={{ marginTop: 6 }}>{concept.copy_direction}</p>
                  )}
                </div>
              ))}
            </div>
            <hr style={{ margin: "14px 0" }} />
            <h3>Experiments</h3>
            <ul className="muted" style={{ margin: "6px 0 0", paddingLeft: 18, lineHeight: 1.7 }}>
              {strategy.experiments.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </section>
        </div>
      )}

      {tab === "Creatives" && (
        <div className="grid" style={{ gap: 20 }}>
          <section>
            <div className="panel-head">
              <h2>Copy variants</h2>
              <Badge tone="info">{copies.length} variants</Badge>
            </div>
            <div className="creative-grid">
              {copies.map((creative) => <CreativeCard key={creative.id} creative={creative} />)}
            </div>
          </section>
          {scripts.length > 0 && (
            <section>
              <div className="panel-head">
                <h2>Video scripts</h2>
                <Badge tone="info">{scripts.length} script</Badge>
              </div>
              <p className="muted small" style={{ marginBottom: 10 }}>
                Script only. No video is generated.
              </p>
              <div className="creative-grid">
                {scripts.map((creative) => <CreativeCard key={creative.id} creative={creative} />)}
              </div>
            </section>
          )}
          <section>
            <div className="panel-head">
              <h2>Image concepts</h2>
              <Badge tone="info">{images.length} visuals</Badge>
            </div>
            <div className="creative-grid">
              {images.map((creative) => <CreativeCard key={creative.id} creative={creative} />)}
            </div>
          </section>
        </div>
      )}

      {tab === "Sources & Evidence" && (
        <div className="grid two">
          <section className="panel">
            <div className="panel-head">
              <h2>Sources</h2>
              {research?.simulated && <Badge tone="simulated">Simulated fallback</Badge>}
            </div>
            <SourceList sources={sources} />
          </section>
          <section className="panel">
            <h2>Research brief</h2>
            {research ? (
              <div className="grid" style={{ gap: 14, marginTop: 12 }}>
                <p className="muted" style={{ lineHeight: 1.6 }}>{research.positioning}</p>
                <div>
                  <h3>ICP</h3>
                  <p className="muted small" style={{ marginTop: 4, lineHeight: 1.55 }}>{research.icp}</p>
                </div>
                <div>
                  <h3>Competitors</h3>
                  {research.competitors.map((competitor) => (
                    <div className="card" key={competitor.name} style={{ marginTop: 8 }}>
                      <div className="spread">
                        <strong>{competitor.name}</strong>
                        <Badge tone="info">{Math.round(competitor.confidence * 100)}% confidence</Badge>
                      </div>
                      <p className="muted small" style={{ marginTop: 4 }}>{competitor.positioning}</p>
                    </div>
                  ))}
                </div>
                <div>
                  <h3>Trends</h3>
                  <ul className="muted" style={{ margin: "6px 0 0", paddingLeft: 18, lineHeight: 1.7 }}>
                    {research.trends.map((trend) => <li key={trend.title}>{trend.title}: {trend.summary}</li>)}
                  </ul>
                </div>
              </div>
            ) : (
              <div className="empty" style={{ marginTop: 12 }}>No research report attached.</div>
            )}
          </section>
        </div>
      )}

      {tab === "Approval" && (
        <div className="grid two">
          <section className="panel">
            <div className="panel-head">
              <h2>Decision</h2>
              <Badge tone={statusTone(campaign.status)}>{campaign.status}</Badge>
            </div>
            <div className="form">
              <label className="field">
                <span>Comment {canDecide ? "(required to reject)" : ""}</span>
                <textarea
                  value={comment}
                  onChange={(event) => setComment(event.target.value)}
                  placeholder="What should the team know?"
                  disabled={!canDecide}
                />
              </label>
              <div className="row">
                <button
                  className="button success"
                  disabled={!canDecide || busy}
                  onClick={() => decide("approve")}
                >
                  Approve campaign
                </button>
                <button
                  className="button danger"
                  disabled={!canDecide || busy || !comment.trim()}
                  onClick={() => decide("reject")}
                >
                  Reject
                </button>
              </div>
              {!canDecide && (
                <p className="muted small">
                  This campaign is already {campaign.status}; approval is one-way.
                </p>
              )}
              {campaign.status === "approved" && (
                <div className="notice">
                  No results yet. Metrics appear after a connected channel reports real activity.
                </div>
              )}
            </div>
          </section>

          <section className="panel">
            <div className="panel-head">
              <h2>History</h2>
              <Badge tone="info">{approvals.length} decisions</Badge>
            </div>
            {approvals.length === 0 ? (
              <div className="empty">No decisions yet.</div>
            ) : (
              <div className="timeline">
                {approvals.map((approval) => (
                  <div className="event artifact" key={approval.id}>
                    <span className="dot" />
                    <div>
                      <div className="event-message">
                        <strong>{approval.decision}</strong> — {approval.comment || "No comment"}
                      </div>
                      <div className="event-meta">{new Date(approval.created_at).toLocaleString()}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
