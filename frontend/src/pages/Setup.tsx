import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../api";
import IntegrationEditor from "../components/IntegrationEditor";
import { markSetupDone } from "../setup";
import type { IntegrationsResponse } from "../types";

export default function Setup() {
  const navigate = useNavigate();
  const [data, setData] = useState<IntegrationsResponse | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<IntegrationsResponse>("/api/integrations")
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load setup"));
  }, []);

  function finish() {
    markSetupDone();
    navigate("/", { replace: true });
  }

  const recommended = data?.items.filter((item) =>
    ["tavily", "google", "openai"].includes(item.provider),
  );

  return (
    <div className="page setup-page">
      <header className="page-head">
        <div>
          <div className="eyebrow">Welcome</div>
          <h1>Connect real data</h1>
          <p className="muted">
            The product works immediately in demo mode. Add free keys now to turn on live
            research integrations only; outbound messaging and calendar actions are outside this demo.
          </p>
        </div>
        <span className="badge badge-info">Step 1 of 1</span>
      </header>

      <div className="callout">
        <div>
          <strong>No paid APIs required</strong>
          <p className="muted small">
            Tavily has a free monthly allowance. Google OAuth is free but needs a Google Cloud
            client. Image generation and the demo LLM work without keys.
          </p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}
      {!data && !error && <div className="empty">Loading setup options…</div>}

      {data && (
        <>
          <div className="grid two">
            {recommended?.map((item) => (
              <IntegrationEditor
                key={item.provider}
                item={item}
                onChanged={setData}
                compact
              />
            ))}
          </div>

          <div className="panel setup-actions">
            <div>
              <h3>{data.required_ready ? "Connections are ready" : "Continue in demo mode"}</h3>
              <p className="muted small">
                You can change every key later in Settings → Integrations. Demo data stays
                clearly labelled as simulated.
              </p>
            </div>
            <div className="row">
              <button className="button ghost" type="button" onClick={finish}>
                {data.required_ready ? "Back to dashboard" : "Skip for now"}
              </button>
              <button className="button primary" type="button" onClick={finish}>
                {data.required_ready ? "Continue" : "Continue with demo"}
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
