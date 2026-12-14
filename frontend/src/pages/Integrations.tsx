import { useEffect, useState } from "react";
import { apiFetch } from "../api";
import IntegrationEditor from "../components/IntegrationEditor";
import type { IntegrationsResponse } from "../types";

export default function Integrations() {
  const [data, setData] = useState<IntegrationsResponse | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    apiFetch<IntegrationsResponse>("/api/integrations")
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load integrations"));
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const google = params.get("google");
    if (!google) return;
    const message = params.get("message") ?? "";
    setNotice(
      google === "connected"
        ? "Google connection saved for the demo integration surface."
        : `Google connection failed. ${message}`,
    );
    window.history.replaceState({}, "", "/integrations");
  }, []);

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <div className="eyebrow">Workspace settings</div>
          <h1>Integrations</h1>
          <p className="muted">
            Add your own free API keys. Keys are encrypted per organization and never returned to
            the browser after saving.
          </p>
        </div>
      </header>

      {notice && (
        <div className={notice.startsWith("Google connected") ? "success-box" : "error-box"}>
          {notice}
        </div>
      )}
      {error && <div className="error-box">{error}</div>}
      {!data && !error && <div className="empty">Loading integration status…</div>}

      {data && (
        <>
          <div className={`callout ${data.required_ready ? "callout-success" : ""}`}>
            <div>
              <strong>
                {data.required_ready
                  ? "Real integrations are configured."
                  : "The demo works without keys."}
              </strong>
              <p className="muted small">
                Tavily can power live research. Messaging and calendar execution are outside the hackathon demo.
                OpenAI-compatible models are optional.
              </p>
            </div>
            <span className={`badge ${data.required_ready ? "badge-success" : "badge-warning"}`}>
              {data.required_ready ? "Ready" : "Setup available"}
            </span>
          </div>

          <div className="grid two">
            {data.items.map((item) => (
              <IntegrationEditor key={item.provider} item={item} onChanged={setData} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
