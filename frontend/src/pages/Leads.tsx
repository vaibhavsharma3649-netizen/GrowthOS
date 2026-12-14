import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import ScoreBar from "../components/ScoreBar";
import type { Brand, ImportResult, Lead } from "../types";

const stages = ["new", "contacted", "qualified", "won", "lost"];

export default function Leads() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [brandId, setBrandId] = useState("");
  const [leads, setLeads] = useState<Lead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [importResult, setImportResult] = useState<ImportResult | null>(null);
  const [selected, setSelected] = useState<Lead | null>(null);
  const [overrideScore, setOverrideScore] = useState("70");
  const [feedback, setFeedback] = useState("");
  const [form, setForm] = useState({ name: "", email: "", company: "", source: "referral", phone: "" });
  const fileRef = useRef<HTMLInputElement | null>(null);

  const loadLeads = useCallback(async (id: string) => {
    setLoading(true);
    try {
      const rows = await apiFetch<Lead[]>(`/api/leads?brand_id=${id}`);
      setLeads(rows);
      setError("");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not load leads");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    apiFetch<Brand[]>("/api/brands")
      .then((rows) => {
        setBrands(rows);
        if (rows.length) {
          setBrandId(rows[0].id);
          loadLeads(rows[0].id);
        } else {
          setLoading(false);
        }
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Could not load brands");
        setLoading(false);
      });
  }, [loadLeads]);

  async function changeStage(lead: Lead, stage: string) {
    try {
      const updated = await apiFetch<Lead>(`/api/leads/${lead.id}`, {
        method: "PATCH",
        body: JSON.stringify({ stage }),
      });
      setLeads((current) => current.map((row) => (row.id === lead.id ? updated : row)));
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not update stage");
    }
  }

  async function importFile(file: File) {
    const data = new FormData();
    data.append("file", file);
    setNotice("");
    try {
      const result = await apiFetch<ImportResult>(`/api/brands/${brandId}/leads/import`, {
        method: "POST",
        body: data,
      });
      setImportResult(result);
      await loadLeads(brandId);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Import failed");
    }
  }

  async function copyPublicLink() {
    if (!brandId) return;
    const link = `${window.location.origin}/f/${brandId}`;
    try {
      await navigator.clipboard.writeText(link);
      setNotice("Public lead form link copied. It works without login.");
    } catch {
      setError("Could not copy the link. Open it manually from the address bar.");
    }
  }

  async function addLead(event: FormEvent) {
    event.preventDefault();
    setNotice("");
    try {
      await apiFetch<Lead>("/api/leads", {
        method: "POST",
        body: JSON.stringify({ brand_id: brandId, ...form }),
      });
      setForm({ name: "", email: "", company: "", source: "referral", phone: "" });
      setNotice("Lead added and scored.");
      await loadLeads(brandId);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not add lead");
    }
  }

  async function saveOverride() {
    if (!selected) return;
    try {
      const updated = await apiFetch<Lead>(`/api/leads/${selected.id}`, {
        method: "PATCH",
        body: JSON.stringify({
          score_override: Number(overrideScore),
          feedback,
        }),
      });
      setLeads((current) => current.map((row) => (row.id === updated.id ? updated : row)));
      setSelected(null);
      setFeedback("");
      setNotice("Manual override saved.");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not override score");
    }
  }

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Leads</p>
          <h1>Pipeline and fit scores</h1>
          <p className="muted">
            Import a CSV, add a lead, and see a bounded score with the reasons behind it.
          </p>
        </div>
        <Badge tone="simulated">Demo scoring model</Badge>
      </header>

      {error && <div className="error-box">{error}</div>}
      {notice && <div className="notice">{notice}</div>}

      <div className="grid two">
        <section className="panel">
          <div className="panel-head">
            <h2>Import & capture</h2>
            <select value={brandId} onChange={(event) => { setBrandId(event.target.value); loadLeads(event.target.value); }}>
              {brands.map((brand) => <option key={brand.id} value={brand.id}>{brand.name}</option>)}
            </select>
          </div>
          <div className="form">
            {brandId && (
              <div className="integration-note">
                <div className="spread">
                  <span>Public form: <code>/f/{brandId}</code></span>
                  <button className="button ghost small" type="button" onClick={copyPublicLink}>
                    Copy link
                  </button>
                </div>
                <a href={`/f/${brandId}`} target="_blank" rel="noreferrer">
                  Open public form
                </a>
              </div>
            )}
            <input
              ref={fileRef}
              type="file"
              accept=".csv,text/csv"
              onChange={(event) => {
                const file = event.target.files?.[0];
                if (file) importFile(file);
              }}
            />
            {importResult && (
              <div className="row">
                <Badge tone="success">{importResult.imported} imported</Badge>
                <Badge tone="warning">{importResult.duplicates} duplicates</Badge>
                <Badge tone={importResult.errors.length ? "danger" : "info"}>
                  {importResult.errors.length} errors
                </Badge>
              </div>
            )}
            {importResult && importResult.errors.length > 0 && (
              <div className="card">
                {importResult.errors.map((row) => (
                  <div className="small muted" key={`${row.row}-${row.message}`}>
                    Row {row.row}: {row.message}
                  </div>
                ))}
              </div>
            )}
            <hr />
            <form className="form" onSubmit={addLead}>
              <div className="grid two" style={{ gap: 10 }}>
                <label className="field"><span>Name</span><input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
                <label className="field"><span>Email</span><input type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></label>
                <label className="field"><span>Company</span><input value={form.company} onChange={(e) => setForm({ ...form, company: e.target.value })} /></label>
                <label className="field"><span>Source</span><select value={form.source} onChange={(e) => setForm({ ...form, source: e.target.value })}><option>referral</option><option>organic</option><option>paid</option><option>cold</option></select></label>
              </div>
              <button className="button primary" type="submit" disabled={!brandId}>Add lead</button>
            </form>
          </div>
        </section>

        <section className="panel">
          <div className="panel-head">
            <h2>Manual review</h2>
            <Badge tone="info">{leads.length} leads</Badge>
          </div>
          {selected ? (
            <div className="form">
              <p className="muted small">
                Override the score for <strong>{selected.name || selected.email}</strong>. This
                marks the lead as manually reviewed.
              </p>
              <label className="field">
                <span>Score (0–100)</span>
                <input type="number" min={0} max={100} value={overrideScore} onChange={(event) => setOverrideScore(event.target.value)} />
              </label>
              <label className="field">
                <span>Feedback</span>
                <textarea value={feedback} onChange={(event) => setFeedback(event.target.value)} placeholder="Why did you override this score?" />
              </label>
              <div className="row">
                <button className="button primary" onClick={saveOverride}>Save override</button>
                <button className="button ghost" onClick={() => setSelected(null)}>Cancel</button>
              </div>
            </div>
          ) : (
            <div className="empty">Select a lead in the table to override its score.</div>
          )}
        </section>
      </div>

      <section className="panel">
        <div className="panel-head">
          <h2>Lead table</h2>
          <span className="muted small">Scores are 0–100 with at least one reason</span>
        </div>
        {loading ? (
          <div className="empty">Loading leads…</div>
        ) : leads.length === 0 ? (
          <div className="empty">No leads yet. Import the fixture CSV or add one manually.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Lead</th>
                  <th>Source</th>
                  <th>Score</th>
                  <th>Reasons</th>
                  <th>Stage</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {leads.map((lead) => (
                  <tr key={lead.id}>
                    <td>
                      <div><strong>{lead.name || "Unnamed"}</strong></div>
                      <div className="muted small">{lead.email}</div>
                      <div className="muted small">{lead.company}</div>
                      {lead.notes && (
                        <div className="muted small" title={lead.notes}>
                          {lead.notes.length > 90 ? `${lead.notes.slice(0, 90)}...` : lead.notes}
                        </div>
                      )}
                    </td>
                    <td><span className="tag">{lead.source}</span></td>
                    <td><ScoreBar score={lead.score} /></td>
                    <td>
                      <div className="chips">
                        {lead.reasons.map((reason, index) => (
                          <span className={`reason ${reason.direction}`} key={`${reason.code}-${index}`} title={`impact ${reason.impact}`}>
                            {reason.label}
                          </span>
                        ))}
                        {lead.manual_override && <Badge tone="warning">Manual</Badge>}
                      </div>
                    </td>
                    <td>
                      <select value={lead.stage} onChange={(event) => changeStage(lead, event.target.value)}>
                        {stages.map((stage) => <option key={stage} value={stage}>{stage}</option>)}
                      </select>
                    </td>
                    <td>
                      <button className="button ghost small" onClick={() => { setSelected(lead); setOverrideScore(String(lead.score)); setFeedback(lead.feedback); }}>
                        Review
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
