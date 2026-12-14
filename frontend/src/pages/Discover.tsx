import { useEffect, useMemo, useState } from "react";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import ScoreBar from "../components/ScoreBar";
import type {
  Brand,
  DiscoveryLead,
  DiscoveryOptions,
  DiscoveryResult,
  ImportResult,
} from "../types";

const emptyOptions: DiscoveryOptions = {
  lead_types: [{ key: "web_design", label: "Needs a website", description: "", default: true }],
  default: "web_design",
  business_type_examples: [],
};

export default function Discover() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [brandId, setBrandId] = useState("");
  const [options, setOptions] = useState<DiscoveryOptions>(emptyOptions);
  const [form, setForm] = useState({
    market: "Boulder, Colorado",
    lead_type: "web_design",
    business_types: "plumber, dentist, hair salon",
    max_leads: "10",
  });
  const [result, setResult] = useState<DiscoveryResult | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [importResult, setImportResult] = useState<ImportResult | null>(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiFetch<Brand[]>("/api/brands"),
      apiFetch<DiscoveryOptions>("/api/discovery/options"),
    ])
      .then(([brandRows, discovery]) => {
        setBrands(brandRows);
        if (brandRows.length) setBrandId(brandRows[0].id);
        setOptions(discovery);
        if (discovery.default) setForm((current) => ({ ...current, lead_type: discovery.default }));
      })
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Could not load discovery options"),
      );
  }, []);

  const selectedLeads = useMemo(
    () => result?.leads.filter((lead) => selected.has(lead.external_id)) ?? [],
    [result, selected],
  );

  async function discover(sample: boolean) {
    if (!brandId) return;
    setBusy(sample ? "sample" : "search");
    setError("");
    setImportResult(null);
    try {
      const body = await apiFetch<DiscoveryResult>(
        `/api/brands/${brandId}/leads/discover`,
        {
          method: "POST",
          body: JSON.stringify({
            sample,
            market: sample ? "" : form.market,
            lead_type: form.lead_type,
            business_types: form.business_types
              .split(",")
              .map((item) => item.trim())
              .filter(Boolean),
            max_leads: Number(form.max_leads) || 10,
          }),
        },
      );
      setResult(body);
      setSelected(new Set(body.leads.map((lead) => lead.external_id)));
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.detail
          : err instanceof Error
            ? err.message
            : "Lead discovery failed",
      );
    } finally {
      setBusy("");
    }
  }

  async function importSelected() {
    if (!brandId || selectedLeads.length === 0) return;
    setBusy("import");
    setError("");
    try {
      const body = await apiFetch<ImportResult>(
        `/api/brands/${brandId}/leads/import-discovered`,
        {
          method: "POST",
          body: JSON.stringify({ leads: selectedLeads }),
        },
      );
      setImportResult(body);
      setSelected(new Set());
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not import discovered leads");
    } finally {
      setBusy("");
    }
  }

  function toggle(externalId: string) {
    setSelected((current) => {
      const next = new Set(current);
      if (next.has(externalId)) next.delete(externalId);
      else next.add(externalId);
      return next;
    });
  }

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <div className="eyebrow">Outbound discovery</div>
          <h1>Lead Engine</h1>
          <p className="muted">
            Find real local businesses with weak or missing websites using free open data. No API
            key required.
          </p>
        </div>
        <Badge tone="success">Open data</Badge>
      </header>

      {error && <div className="error-box">{error}</div>}
      {importResult && (
        <div className="success-box">
          Imported {importResult.imported} leads · {importResult.duplicates} duplicates ·{" "}
          {importResult.errors.length} errors. <a href="/leads">Open pipeline →</a>
        </div>
      )}

      <section className="panel">
        <div className="panel-head">
          <h2>What should we look for?</h2>
          <select value={brandId} onChange={(event) => setBrandId(event.target.value)}>
            {brands.map((brand) => (
              <option key={brand.id} value={brand.id}>
                {brand.name}
              </option>
            ))}
          </select>
        </div>
        <div className="form">
          <div className="grid two" style={{ gap: 14 }}>
            <label className="field">
              <span>Market</span>
              <input
                value={form.market}
                onChange={(event) => setForm({ ...form, market: event.target.value })}
                placeholder="Austin, Texas"
              />
            </label>
            <label className="field">
              <span>Lead type</span>
              <select
                value={form.lead_type}
                onChange={(event) => setForm({ ...form, lead_type: event.target.value })}
              >
                {options.lead_types.map((item) => (
                  <option key={item.key} value={item.key}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span>Business types (comma-separated)</span>
              <input
                value={form.business_types}
                onChange={(event) => setForm({ ...form, business_types: event.target.value })}
                placeholder="plumber, dentist, hair salon"
              />
            </label>
            <label className="field">
              <span>Max leads</span>
              <input
                type="number"
                min={1}
                max={50}
                value={form.max_leads}
                onChange={(event) => setForm({ ...form, max_leads: event.target.value })}
              />
            </label>
          </div>
          <div className="row">
            <button
              className="button primary"
              type="button"
              onClick={() => discover(false)}
              disabled={Boolean(busy) || !brandId}
            >
              {busy === "search" ? "Searching open data…" : "Find real leads"}
            </button>
            <button
              className="button ghost"
              type="button"
              onClick={() => discover(true)}
              disabled={Boolean(busy) || !brandId}
            >
              {busy === "sample" ? "Loading sample…" : "Try offline sample"}
            </button>
          </div>
          <p className="muted small">
            Real searches visit public data sources and can take 30-120 seconds. The offline sample
            is instant and clearly labelled.
          </p>
        </div>
      </section>

      {result && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <h2>{result.sample ? "Offline sample results" : `Results for ${result.market}`}</h2>
              <p className="muted small">
                {result.lead_type_label || result.lead_type} · {result.leads_total} shown of{" "}
                {result.leads_available} qualified businesses
              </p>
            </div>
            <div className="row">
              <Badge tone={result.sample ? "simulated" : "success"}>
                {result.sample ? "Sample data" : "Live open data"}
              </Badge>
              <button
                className="button success small"
                type="button"
                onClick={importSelected}
                disabled={Boolean(busy) || selectedLeads.length === 0}
              >
                {busy === "import"
                  ? "Importing…"
                  : `Import selected (${selectedLeads.length})`}
              </button>
            </div>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th />
                  <th>Business</th>
                  <th>Why it is a lead</th>
                  <th>Contact</th>
                  <th>Tier</th>
                  <th>Score</th>
                </tr>
              </thead>
              <tbody>
                {result.leads.map((lead) => (
                  <DiscoveryRow
                    key={lead.external_id}
                    lead={lead}
                    checked={selected.has(lead.external_id)}
                    onToggle={() => toggle(lead.external_id)}
                  />
                ))}
              </tbody>
            </table>
          </div>
          {result.leads.length === 0 && (
            <div className="empty">No qualified leads in this search. Try another market or type.</div>
          )}
        </section>
      )}
    </div>
  );
}

function DiscoveryRow({
  lead,
  checked,
  onToggle,
}: {
  lead: DiscoveryLead;
  checked: boolean;
  onToggle: () => void;
}) {
  const location = [lead.city, lead.state].filter(Boolean).join(", ");
  return (
    <tr>
      <td>
        <input type="checkbox" checked={checked} onChange={onToggle} />
      </td>
      <td>
        <div>
          <strong>{lead.company}</strong>
        </div>
        <div className="muted small">{location || lead.address}</div>
        {lead.website && <div className="muted small">{lead.website}</div>}
      </td>
      <td>
        <div className="small">{lead.why || "Qualified opportunity"}</div>
        <div className="chips" style={{ marginTop: 6 }}>
          <span className="tag">{lead.confidence || "unrated"}</span>
          {lead.category && <span className="tag">{lead.category}</span>}
        </div>
      </td>
      <td>
        <div className="small">{lead.email || "No email found"}</div>
        <div className="muted small">{lead.phone || "No phone"}</div>
      </td>
      <td>
        <span
          className={`badge ${
            lead.tier === "A" ? "badge-success" : lead.tier === "B" ? "badge-warning" : "badge-info"
          }`}
        >
          {lead.tier || "?"}
        </span>
      </td>
      <td>
        <ScoreBar score={lead.score} />
      </td>
    </tr>
  );
}
