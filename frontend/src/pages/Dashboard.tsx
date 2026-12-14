import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ApiError, apiFetch } from "../api";
import Badge from "../components/Badge";
import KpiCard from "../components/KpiCard";
import type { Brand, Dashboard as DashboardData } from "../types";

function money(value: number): string {
  return `$${value.toLocaleString(undefined, { maximumFractionDigits: 0 })}`;
}

export default function Dashboard() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [brandId, setBrandId] = useState("");
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<Brand[]>("/api/brands")
      .then((rows) => {
        setBrands(rows);
        if (rows.length) setBrandId(rows[0].id);
        else setLoading(false);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Could not load brands");
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (!brandId) return;
    setLoading(true);
    apiFetch<DashboardData>(`/api/brands/${brandId}/dashboard`)
      .then((body) => {
        setData(body);
        setError("");
      })
      .catch((err) => setError(err instanceof ApiError ? err.detail : "Could not load dashboard"))
      .finally(() => setLoading(false));
  }, [brandId]);

  const totals = data?.totals;
  const campaignChart = (data?.campaigns ?? []).map((campaign) => ({
    name: campaign.name.length > 18 ? `${campaign.name.slice(0, 18)}…` : campaign.name,
    spend: campaign.spend,
    leads: campaign.leads,
  }));
  const scoreChart = Object.entries(data?.score_buckets ?? {}).map(([bucket, count]) => ({
    bucket,
    count,
  }));
  const stageEntries = Object.entries(data?.leads_by_stage ?? {});
  const stageMax = Math.max(1, ...stageEntries.map(([, count]) => count));

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Dashboard</p>
          <h1>Performance and pipeline</h1>
          <p className="muted">Campaign totals, lead stages, and score distribution for the brand.</p>
        </div>
        <div className="row">
          <select value={brandId} onChange={(event) => setBrandId(event.target.value)}>
            {brands.map((brand) => <option key={brand.id} value={brand.id}>{brand.name}</option>)}
          </select>
          {data && <Badge tone={data.simulated ? "simulated" : "success"}>{data.simulated ? "Simulated metrics" : "Live metrics"}</Badge>}
        </div>
      </header>

      {error && <div className="error-box">{error}</div>}
      {loading && <div className="empty">Loading dashboard…</div>}

      {!loading && data && totals && (
        <>
          <div className="grid kpis">
            <KpiCard label="Impressions" value={totals.impressions.toLocaleString()} />
            <KpiCard label="Clicks" value={totals.clicks.toLocaleString()} />
            <KpiCard label="Spend" value={money(totals.spend)} />
            <KpiCard label="CTR" value={`${(totals.ctr * 100).toFixed(2)}%`} />
            <KpiCard label="Leads" value={totals.leads} />
            <KpiCard label="Qualified" value={totals.qualified_leads} />
            <KpiCard label="Meetings" value={totals.meetings} />
            <KpiCard label="Conversions" value={totals.conversions} />
            <KpiCard label="Revenue" value={money(totals.revenue)} />
          </div>

          <div className="grid two">
            <section className="panel">
              <div className="panel-head">
                <h2>Campaign spend and leads</h2>
                <Badge tone="info">{data.campaigns.length} campaigns</Badge>
              </div>
              {campaignChart.length ? (
                <div style={{ width: "100%", height: 280 }}>
                  <ResponsiveContainer>
                    <BarChart data={campaignChart} barGap={4}>
                      <CartesianGrid stroke="var(--border)" strokeDasharray="3 6" vertical={false} />
                      <XAxis
                        dataKey="name"
                        tick={{ fill: "var(--text-tertiary)", fontSize: 11 }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis
                        tick={{ fill: "var(--text-tertiary)", fontSize: 11 }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <Tooltip
                        cursor={{ fill: "rgba(20, 23, 21, 0.04)" }}
                        contentStyle={{
                          background: "var(--surface)",
                          border: "1px solid var(--border)",
                          borderRadius: 8,
                          boxShadow: "var(--shadow-popover)",
                        }}
                        labelStyle={{ color: "var(--text)", fontWeight: 600 }}
                        itemStyle={{ color: "var(--text-secondary)" }}
                      />
                      <Bar dataKey="spend" fill="#0d6e4e" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="leads" fill="#8bb9a7" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="empty">No campaigns yet.</div>
              )}
            </section>

            <section className="panel">
              <div className="panel-head">
                <h2>Score distribution</h2>
                <Badge tone="info">{scoreChart.reduce((sum, row) => sum + row.count, 0)} leads</Badge>
              </div>
              <div style={{ width: "100%", height: 280 }}>
                <ResponsiveContainer>
                  <BarChart data={scoreChart}>
                    <CartesianGrid stroke="var(--border)" strokeDasharray="3 6" vertical={false} />
                    <XAxis
                      dataKey="bucket"
                      tick={{ fill: "var(--text-tertiary)", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis
                      allowDecimals={false}
                      tick={{ fill: "var(--text-tertiary)", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      cursor={{ fill: "rgba(20, 23, 21, 0.04)" }}
                      contentStyle={{
                        background: "var(--surface)",
                        border: "1px solid var(--border)",
                        borderRadius: 8,
                        boxShadow: "var(--shadow-popover)",
                      }}
                      labelStyle={{ color: "var(--text)", fontWeight: 600 }}
                      itemStyle={{ color: "var(--text-secondary)" }}
                    />
                    <Bar dataKey="count" fill="#0d6e4e" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>

          <div className="grid two">
            <section className="panel">
              <div className="panel-head">
                <h2>Campaign table</h2>
                <span className="muted small">
                  Freshness: {data.latest_metric_at ? new Date(data.latest_metric_at).toLocaleString() : "no metrics"}
                </span>
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr><th>Campaign</th><th>Status</th><th>Impr.</th><th>Clicks</th><th>Spend</th><th>Leads</th><th>CTR</th></tr>
                  </thead>
                  <tbody>
                    {data.campaigns.map((campaign) => (
                      <tr key={campaign.id}>
                        <td>{campaign.name}</td>
                        <td><Badge tone={campaign.status === "approved" ? "success" : "info"}>{campaign.status}</Badge></td>
                        <td>{campaign.impressions.toLocaleString()}</td>
                        <td>{campaign.clicks.toLocaleString()}</td>
                        <td>{money(campaign.spend)}</td>
                        <td>{campaign.leads}</td>
                        <td>{(campaign.ctr * 100).toFixed(2)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            <section className="panel">
              <div className="panel-head">
                <h2>Leads by stage</h2>
                <Badge tone="info">{stageEntries.length} stages</Badge>
              </div>
              {stageEntries.length === 0 ? (
                <div className="empty">No leads yet.</div>
              ) : (
                <div className="bar-list">
                  {stageEntries.map(([stage, count]) => (
                    <div className="bar-row" key={stage}>
                      <span className="muted">{stage}</span>
                      <div className="bar-track">
                        <div className="bar-fill" style={{ width: `${(count / stageMax) * 100}%` }} />
                      </div>
                      <span>{count}</span>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>
        </>
      )}
    </div>
  );
}
