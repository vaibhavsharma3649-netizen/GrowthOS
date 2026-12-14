import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";
import { ApiError, apiFetch } from "../api";
import type { PublicBrand } from "../types";

const emptyForm = {
  name: "",
  email: "",
  company: "",
  phone: "",
  message: "",
  website: "",
};

export default function PublicLeadForm() {
  const { brandId } = useParams();
  const [brand, setBrand] = useState<PublicBrand | null>(null);
  const [form, setForm] = useState(emptyForm);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!brandId) return;
    apiFetch<PublicBrand>(`/api/public/brands/${brandId}`)
      .then((body) => {
        setBrand(body);
        setError("");
      })
      .catch((err) => {
        setError(err instanceof ApiError ? err.detail : "This form is unavailable.");
      })
      .finally(() => setLoading(false));
  }, [brandId]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!brandId) return;
    setSubmitting(true);
    setError("");
    try {
      await apiFetch(`/api/public/brands/${brandId}/leads`, {
        method: "POST",
        body: JSON.stringify(form),
      });
      setSubmitted(true);
      setForm(emptyForm);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Could not send your request.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="public-shell">
        <div className="spinner" />
      </div>
    );
  }

  if (!brand) {
    return (
      <div className="public-shell">
        <section className="panel public-panel">
          <h1>Form unavailable</h1>
          <p className="muted">{error || "This lead form does not exist."}</p>
        </section>
      </div>
    );
  }

  return (
    <div className="public-shell">
      <section className="panel public-panel">
        <p className="eyebrow">Contact {brand.name}</p>
        <h1>Tell us what you want to improve</h1>
        <p className="muted">
          Share a few details and the {brand.name} team will follow up. No account is needed.
        </p>

        {submitted ? (
          <div className="success-box" style={{ marginTop: 18 }}>
            <strong>Thanks. Your request was received.</strong>
            <p className="small" style={{ margin: "6px 0 0" }}>
              The team can now review and score your request in the pipeline.
            </p>
            <button
              className="button ghost small"
              style={{ marginTop: 12 }}
              onClick={() => setSubmitted(false)}
            >
              Send another request
            </button>
          </div>
        ) : (
          <form className="form" onSubmit={submit} style={{ marginTop: 18 }}>
            <div className="grid two" style={{ gap: 12 }}>
              <label className="field">
                <span>Name</span>
                <input
                  value={form.name}
                  onChange={(event) => setForm({ ...form, name: event.target.value })}
                  autoComplete="name"
                />
              </label>
              <label className="field">
                <span>Email *</span>
                <input
                  type="email"
                  required
                  value={form.email}
                  onChange={(event) => setForm({ ...form, email: event.target.value })}
                  autoComplete="email"
                />
              </label>
              <label className="field">
                <span>Company</span>
                <input
                  value={form.company}
                  onChange={(event) => setForm({ ...form, company: event.target.value })}
                  autoComplete="organization"
                />
              </label>
              <label className="field">
                <span>Phone</span>
                <input
                  type="tel"
                  value={form.phone}
                  onChange={(event) => setForm({ ...form, phone: event.target.value })}
                  autoComplete="tel"
                />
              </label>
            </div>
            <label className="field">
              <span>What do you want to improve?</span>
              <textarea
                value={form.message}
                onChange={(event) => setForm({ ...form, message: event.target.value })}
                placeholder="A short note about your goal, timing, or budget."
              />
            </label>
            <label className="honeypot" aria-hidden="true">
              <span>Website</span>
              <input
                tabIndex={-1}
                autoComplete="off"
                value={form.website}
                onChange={(event) => setForm({ ...form, website: event.target.value })}
              />
            </label>
            {error && <div className="error-box">{error}</div>}
            <button className="button primary" type="submit" disabled={submitting}>
              {submitting ? "Sending..." : "Send request"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
