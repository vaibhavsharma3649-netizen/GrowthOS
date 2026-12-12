import Badge from "./Badge";
import type { Task } from "../types";

export default function TaskTimeline({ task }: { task: Task | null }) {
  if (!task) {
    return <div className="empty">Run the workflow to see live research, strategy, and creative events.</div>;
  }
  const tone =
    task.status === "completed"
      ? "success"
      : task.status === "failed"
        ? "danger"
        : task.status === "cancelled"
          ? "warning"
          : "info";
  return (
    <div className="card">
      <div className="spread" style={{ marginBottom: 10 }}>
        <div className="row">
          <Badge tone={tone}>Task {task.status}</Badge>
          {task.research?.simulated && <Badge tone="simulated">Simulated research</Badge>}
        </div>
        <span className="muted small">{task.objective}</span>
      </div>
      {task.error && <div className="error-box" style={{ marginBottom: 10 }}>{task.error}</div>}
      <div className="timeline">
        {task.events.map((event) => (
          <div
            key={event.id}
            className={`event ${event.type === "artifact" ? "artifact" : ""} ${
              event.message.toLowerCase().includes("failed") ? "error" : ""
            }`}
          >
            <span className="dot" />
            <div>
              <div className="event-message">{event.message}</div>
              <div className="event-meta">
                {new Date(event.created_at).toLocaleTimeString()} · {event.type}
              </div>
            </div>
          </div>
        ))}
        {task.events.length === 0 && <div className="empty">Waiting for the first event…</div>}
      </div>
    </div>
  );
}
