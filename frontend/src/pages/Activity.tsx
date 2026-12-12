import { useEffect, useState } from "react";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import type { ActivityItem } from "../types";

function detail(item: ActivityItem): string {
  const meta = item.meta || {};
  if (typeof meta.message === "string") return meta.message;
  if (typeof meta.comment === "string" && meta.comment) return meta.comment;
  if (typeof meta.status === "string") return `status: ${meta.status}`;
  return item.entity_type;
}

export default function Activity() {
  const [items, setItems] = useState<ActivityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<ActivityItem[]>("/api/activity")
      .then(setItems)
      .catch((err) => setError(err instanceof ApiError ? err.detail : "Could not load activity"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Activity</p>
          <h1>Audit trail</h1>
          <p className="muted">Approvals, workflow events, and seeded demo actions, newest first.</p>
        </div>
        <Badge tone="simulated">Simulated events labelled</Badge>
      </header>

      {error && <div className="error-box">{error}</div>}

      <section className="panel">
        {loading ? (
          <div className="empty">Loading activity…</div>
        ) : items.length === 0 ? (
          <div className="empty">No activity yet. Run a workflow or approve a campaign.</div>
        ) : (
          <div className="activity">
            {items.map((item, index) => {
              const simulated =
                item.meta?.simulated === true ||
                item.action.startsWith("seed.") ||
                item.action.startsWith("task.");
              return (
                <div className="activity-row" key={`${item.entity_id}-${index}`}>
                  <span className="activity-time">{new Date(item.created_at).toLocaleString()}</span>
                  <div>
                    <div className="row">
                      <strong>{item.action}</strong>
                      {simulated && <Badge tone="simulated">Simulated</Badge>}
                    </div>
                    <div className="muted small" style={{ marginTop: 3 }}>{detail(item)}</div>
                  </div>
                  <span className="muted small">{item.user_email || item.entity_type}</span>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
