import { useEffect, useState } from "react";
import { ApiError, apiFetch } from "../api";
import type {
  IntegrationStatus,
  IntegrationTestResult,
  IntegrationsResponse,
} from "../types";

const FIELD_LABELS: Record<string, string> = {
  api_key: "API key",
  client_id: "OAuth client ID",
  client_secret: "OAuth client secret",
  base_url: "Base URL",
  model: "Default model",
  research_model: "Research model",
  strategy_model: "Strategy model",
  copy_model: "Copy model",
  script_model: "Script model",
  chat_model: "Chat model",
};

const SECRET_FIELDS = new Set(["api_key", "client_secret"]);

function tone(item: IntegrationStatus): string {
  if (item.is_connected) return "success";
  if (item.status === "error") return "danger";
  if (item.status === "needs_oauth" || item.status === "not_installed") return "warning";
  if (item.configured) return "info";
  return "";
}

function statusLabel(item: IntegrationStatus): string {
  if (item.is_connected) return "Connected";
  if (item.status === "needs_oauth") return "Needs OAuth";
  if (item.status === "not_installed") return "Not installed";
  if (item.status === "error") return "Error";
  if (item.status === "built_in") return "Built in";
  if (item.configured) return "Saved";
  return "Not configured";
}

function fieldValue(item: IntegrationStatus, field: string): string {
  if (SECRET_FIELDS.has(field)) return "";
  return item.details[field] ?? "";
}

export default function IntegrationEditor({
  item,
  onChanged,
  compact = false,
}: {
  item: IntegrationStatus;
  onChanged: (next: IntegrationsResponse) => void;
  compact?: boolean;
}) {
  const [values, setValues] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    const next: Record<string, string> = {};
    for (const field of [...item.required_fields, ...item.optional_fields]) {
      next[field] = fieldValue(item, field);
    }
    setValues(next);
  }, [item]);

  const fields = [...item.required_fields, ...item.optional_fields];

  async function save() {
    setBusy("save");
    setError("");
    setMessage("");
    try {
      const next = await apiFetch<IntegrationsResponse>(`/api/integrations/${item.provider}`, {
        method: "PUT",
        body: JSON.stringify({ config: values }),
      });
      onChanged(next);
      setMessage("Saved securely for this workspace.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save integration");
    } finally {
      setBusy("");
    }
  }

  async function test() {
    setBusy("test");
    setError("");
    setMessage("");
    try {
      const result = await apiFetch<IntegrationTestResult>(
        `/api/integrations/${item.provider}/test`,
        { method: "POST" },
      );
      setMessage(result.message);
      if (!result.ok) setError(result.message);
      const next = await apiFetch<IntegrationsResponse>("/api/integrations");
      onChanged(next);
    } catch (err) {
      if (err instanceof ApiError) setError(err.detail);
      else setError(err instanceof Error ? err.message : "Connection test failed");
    } finally {
      setBusy("");
    }
  }

  async function connectGoogle() {
    setBusy("connect");
    setError("");
    setMessage("");
    try {
      const result = await apiFetch<{ url: string }>("/api/integrations/google/connect");
      window.location.assign(result.url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start Google OAuth");
      setBusy("");
    }
  }

  async function disconnect() {
    setBusy("disconnect");
    setError("");
    setMessage("");
    try {
      const next = await apiFetch<IntegrationsResponse>(`/api/integrations/${item.provider}`, {
        method: "DELETE",
      });
      onChanged(next);
      setMessage("Credentials removed.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not remove credentials");
    } finally {
      setBusy("");
    }
  }

  return (
    <section className={`panel integration-card${compact ? " tight" : ""}`}>
      <div className="spread">
        <div>
          <div className="row">
            <h3>{item.label}</h3>
            {item.required && <span className="badge badge-warning">Recommended</span>}
            <span className={`badge${tone(item) ? ` badge-${tone(item)}` : ""}`}>
              {statusLabel(item)}
            </span>
          </div>
          <p className="muted small integration-description">{item.description}</p>
        </div>
        {item.docs_url && (
          <a
            className="button ghost small"
            href={item.docs_url}
            target="_blank"
            rel="noreferrer"
          >
            Get credentials
          </a>
        )}
      </div>

      {fields.length > 0 && (
        <div className="form integration-form">
          {fields.map((field) => (
            <label className="field" key={field}>
              <span>
                {FIELD_LABELS[field] ?? field}
                {item.required_fields.includes(field) ? " *" : " (optional)"}
              </span>
              <input
                type={SECRET_FIELDS.has(field) ? "password" : field === "base_url" ? "url" : "text"}
                value={values[field] ?? ""}
                placeholder={
                  SECRET_FIELDS.has(field) && item.details[field]
                    ? `Saved as ${item.details[field]}`
                    : field === "base_url"
                      ? "https://integrate.api.nvidia.com/v1"
                      : field === "model"
                        ? "Model ID from build.nvidia.com"
                        : field.endsWith("_model")
                          ? "Optional task-specific model ID"
                          : ""
                }
                onChange={(event) =>
                  setValues((current) => ({ ...current, [field]: event.target.value }))
                }
                autoComplete="off"
              />
            </label>
          ))}
        </div>
      )}

      {item.provider === "openai" && (
        <div className="integration-note">
          For NVIDIA Build, use base URL <code>https://integrate.api.nvidia.com/v1</code> and an
          API key that starts with <code>nvapi-</code>. Research, strategy, copy, script, and chat
          can each use a different model. Blank task fields fall back to the default model.
        </div>
      )}

      {item.provider === "google" && (
        <div className="integration-note">
          Add this authorized redirect URI in Google Cloud:{" "}
          <code>http://localhost:8000/api/integrations/google/callback</code>. If OAuth is not
          connected, meeting reminders still use the `.ics` and `mailto:` fallbacks.
        </div>
      )}

      {item.provider === "leadgen" && (
        <div className="integration-note">
          Lead Engine is open-source and needs no API key. The discovery connector is installed
          separately from the web app.
        </div>
      )}

      {message && <div className="success-box">{message}</div>}
      {error && <div className="error-box">{error}</div>}
      {item.last_error && !error && <div className="error-box">{item.last_error}</div>}

      <div className="row">
        {fields.length > 0 && (
          <button
            className="button primary small"
            type="button"
            onClick={save}
            disabled={Boolean(busy)}
          >
            {busy === "save" ? "Saving…" : "Save credentials"}
          </button>
        )}
        {item.provider === "google" && item.configured && (
          <button
            className="button success small"
            type="button"
            onClick={connectGoogle}
            disabled={Boolean(busy)}
          >
            {busy === "connect"
              ? "Opening Google…"
              : item.is_connected
                ? "Reconnect Google"
                : "Connect Google"}
          </button>
        )}
        {item.configured && (
          <button
            className="button ghost small"
            type="button"
            onClick={test}
            disabled={Boolean(busy)}
          >
            {busy === "test" ? "Testing…" : "Test connection"}
          </button>
        )}
        {item.configured && fields.length > 0 && (
          <button
            className="button danger small"
            type="button"
            onClick={disconnect}
            disabled={Boolean(busy)}
          >
            {busy === "disconnect" ? "Removing…" : "Remove"}
          </button>
        )}
      </div>
    </section>
  );
}
